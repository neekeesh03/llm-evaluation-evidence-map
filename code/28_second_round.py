#!/usr/bin/env python3
"""Second-round checks (6 December 2026): rule-based eligibility and role audit, contrary-evidence screen summary,
and a census of within-group comparisons behind Fig. 6. Reads only files in 03_Evidence/; writes
04_Outputs/results/second_round_audit.json and 01_Paper/tables/sup_audit.tex and sup_contrary.tex.

The audit is a second pass by rule, not an independent human re-screen: it re-derives the eligibility answer from the
six recorded criteria, and asks whether any claim's count of direct studies depends on records whose role is a method
proposal or background rather than a study of evaluation.
"""
import csv, itertools, json, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "03_Evidence" / "data"
RES = ROOT / "04_Outputs" / "results"
TAB = ROOT / "01_Paper" / "tables"
B = chr(92)


def read(p, enc="utf-8-sig"):
    with open(p, encoding=enc, newline="") as fh:
        return list(csv.DictReader(fh))


S = {s["study_id"]: s for s in read(DATA / "studies.csv")}
H = [s for s in S.values() if s["set"] == "H77"]
crit = ["E1_english", "E2_date", "E3_llm", "E4_evaluation_in_scope", "E5_object", "E6_full_text"]
rederived = {s["study_id"]: ("yes" if all(s[c] in ("yes", "full text", "article text") for c in crit[:5]) and s["role_v2"] != "background" else "no")
             for s in H}
agree = sum((rederived[s["study_id"]] == "yes") == (s["eligible_v2"] == "yes") for s in H)
out = {"h77_n": len(H), "h77_eligible_recorded": sum(s["eligible_v2"] == "yes" for s in H),
       "h77_background_or_unverified": sum(s["eligible_v2"] != "yes" for s in H),
       "rederived_agrees": agree, "rederived_disagrees": len(H) - agree}

CE = read(DATA / "claim_evidence.csv")
rows = []
for c in ("C1", "C2", "C3", "C4"):
    d = {r["study_id"] for r in CE if r["claim_id"] == c and r["support_code"] == "direct"}
    nm = {x for x in d if S[x]["role_v2"] not in ("primary-method", "background")}
    nmf = {x for x in nm if next(r["access"] for r in CE if r["claim_id"] == c and r["study_id"] == x and r["support_code"] == "direct") in ("yes", "full text", "article text")}
    s09 = len(nmf | ({"S09"} if "S09" in nm else set()))
    rows.append((c, len(d), len(nm), len(nmf), sorted(d - nm)))
    out.setdefault("s09_recoded_full_text", {})[c] = s09
out["role_sensitivity"] = {c: {"direct": a, "direct_without_method_or_background_records": b, "and_full_text_only": f, "dropped": drop}
                           for c, a, b, f, drop in rows}

# contrary-evidence screen
Rq = read(ROOT / "03_Evidence" / "contrary_search" / "requests.csv")
Rc = read(ROOT / "03_Evidence" / "contrary_search" / "records.csv")
Cs = read(ROOT / "03_Evidence" / "contrary_search" / "contrary_screen.csv")
out["contrary"] = {"queries": len(Rq), "records_returned": len(Rc), "unique_records": len({r["arxiv_id"] for r in Rc}),
                   "abstracts_read": len(Cs), "contrary_or_conditional": sum(r["coding"] == "contrary-conditional" for r in Cs),
                   "consistent": sum(r["coding"] == "consistent" for r in Cs), "neutral": sum(r["coding"] == "neutral" for r in Cs),
                   "claims_with_contrary_or_conditional": sorted({r["claim"] for r in Cs if r["coding"] == "contrary-conditional"})}

# census of within-group comparisons (percentage-unit metrics): why Fig. 6 cannot be made exhaustive by rule
V = read(DATA / "results_values.csv")
G = collections.defaultdict(list)
for r in V:
    if r["metric"].endswith("_pct"):
        try:
            G[(r["result_id"], r["dataset"], r["model"], r["metric"])].append((r["condition"], float(r["value"])))
        except ValueError:
            pass
pairs = [(k, a, b) for k, l in G.items() if len(l) > 1 for a, b in itertools.combinations(l, 2)]
d = sorted(abs(b[1] - a[1]) for k, a, b in pairs)
out["census"] = {"groups_with_two_or_more_conditions": sum(len(l) > 1 for l in G.values()), "condition_pairs": len(pairs),
                 "result_groups_with_pairs": len({k[0] for k, a, b in pairs}),
                 "median_abs_difference": round(d[len(d) // 2], 1), "max_abs_difference": round(d[-1], 1)}
(RES / "second_round_audit.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

esc = lambda s: s.replace("_", B + "_").replace("%", B + "%").replace("&", B + "&")
lines = [B + "begin{table}[H]", B + "scriptsize", B + "caption{Direct studies per claim after dropping records whose role is a method proposal or background (second-pass rule check; counts of distinct studies).}" + B + "label{tab:audit}",
         B + "begin{tabular}{@{}lcccp{4.6cm}@{}}", B + "toprule", "Claim & Direct (as coded) & Without method or background records & And full text only & Dropped records" + B * 2, B + "midrule"]
for c, a, b, f, drop in rows:
    lines.append(f"{c} & {a} & {b} & {f} & {', '.join(drop) if drop else '---'}" + B * 2)
lines += [B + "bottomrule", B + "end{tabular}", B + "end{table}", ""]
(TAB / "sup_audit.tex").write_text("\n".join(lines), encoding="utf-8")

lines = [B + "begin{table}[H]", B + "scriptsize", B + "caption{Records read in the contrary-evidence screen (abstract level; author-coded and not validated). arXiv identifiers.}" + B + "label{tab:contrary}",
         B + "begin{tabular}{@{}llp{7.4cm}p{2.4cm}@{}}", B + "toprule", "Claim & arXiv & Finding in the abstract & Coding" + B * 2, B + "midrule"]
for r in sorted(Cs, key=lambda r: (r["claim"], r["coding"])):
    lines.append(f"{r['claim']} & {r['arxiv_id']} & {esc(r['abstract_finding'])} & {r['coding']}" + B * 2 + "[1pt]")
lines += [B + "bottomrule", B + "end{tabular}", B + "end{table}", ""]
(TAB / "sup_contrary.tex").write_text("\n".join(lines), encoding="utf-8")
print(json.dumps(out, indent=1))
