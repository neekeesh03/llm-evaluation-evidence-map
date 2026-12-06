#!/usr/bin/env python3
"""Corpus descriptives and the internal robustness analyses of protocol v2 section 11 (A1, A3-A9).
All outputs are written to 04_Outputs/results/. These are internal analyses, not external validation.
"""
import collections, csv, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
EV, DATA, RES = ROOT / "03_Evidence", ROOT / "03_Evidence" / "data", ROOT / "04_Outputs" / "results"
(RES / "tables").mkdir(parents=True, exist_ok=True)
csv.field_size_limit(10**9)
def read(p):
    with open(p, encoding="utf-8", errors="ignore") as fh:
        return list(csv.DictReader(fh))
def write(name, rows):
    with open(RES / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())
def pct(a, b): return round(100 * a / b, 1)
out = {}

H = EV / "screening_historical"
em = [r for r in read(DATA / "evidence_map_77_historical.csv") if r["Study ID"].startswith("FINAL-")]

# ---- historical flow (row counts of archived files)
stages = ["stage1_raw_corpus", "stage2_deduplicated", "stage2_duplicates_removed", "stage3_screened", "stage3_include_maybe",
          "stage5_eligibility", "stage7_final_included", "FINAL_CORPUS_82papers", "FINAL_CORPUS_CLEAN"]
out["historical_stage_rows"] = {s: len(read(H / f"{s}.csv")) for s in stages if (H / f"{s}.csv").exists()}
out["historical_stage5_exclusion_codes"] = dict(collections.Counter(
    r["Stage 5 Exclusion Code"] for r in read(H / "stage5_eligibility.csv") if r["Stage 5 Exclusion Code"]))

# ---- corpus profile
c = lambda k: dict(collections.Counter(r[k] for r in em))
out["H77"] = {"n": len(em), "theme": c("Primary theme"), "publication_form": c("Recorded publication form"),
              "route": c("Identification route"), "study_type": c("Study type"), "role_in_synthesis": c("Role in synthesis"),
              "year": dict(sorted(collections.Counter(r["Year"] for r in em).items())),
              "n_2023_or_later": sum(int(r["Year"]) >= 2023 for r in em),
              "pct_2023_or_later": pct(sum(int(r["Year"]) >= 2023 for r in em), len(em)),
              "pct_preprint": pct(sum(r["Recorded publication form"] == "Preprint" for r in em), len(em)),
              "distinct_method_descriptions": len({r["Method / evaluation object"] for r in em}),
              "distinct_qualifying_statements": len({r["Qualifying evidence"] for r in em}),
              "distinct_residual_statements": len({r["Residual uncertainty / synthesis boundary"] for r in em}),
              "distinct_central_findings": len({r["Central finding / synthesis contribution"] for r in em})}
prof = []
for t in sorted({r["Primary theme"] for r in em}):
    v = [r for r in em if r["Primary theme"] == t]
    row = {"theme": t, "n": len(v)}
    for f in ("Preprint", "Journal Article", "Conference Paper"):
        row[f] = sum(r["Recorded publication form"] == f for r in v)
    row["backward_traced"] = sum(r["Identification route"].lower().startswith("back") for r in v)
    row["y2023_or_later"] = sum(int(r["Year"]) >= 2023 for r in v)
    prof.append(row)
write("tables/corpus_profile.csv", prof)

# ---- A1 historical prioritisation score: drop-one sensitivity (frozen metadata)
s7 = read(H / "stage7_final_included.csv")
dims = ["QS: Theme Relevance", "QS: Technical Depth", "QS: Venue/Citation Influence", "QS: Recency", "QS: Research Gap Contribution"]
for r in s7:
    r["_v"] = [int(r[d]) for d in dims]; assert sum(r["_v"]) == int(r["QS: TOTAL"])
core = {r["Record ID"] for r in s7 if r["Final Category"] == "Core"}
a1 = []
for i, d in enumerate(dims):
    keep = {r["Record ID"] for r in s7 if sum(v for j, v in enumerate(r["_v"]) if j != i) >= 7}
    a1.append({"dropped_dimension": d.replace("QS: ", ""), "retained": len(keep), "shared_with_core": len(keep & core),
               "core_lost": len(core - keep), "newly_retained": len(keep - core), "pct_core_lost": pct(len(core - keep), len(core))})
write("A1_score_drop_one.csv", a1)
# same analysis with the looser cut of 6 of the remaining 8 points (75%), since 7 of 8 is proportionally stricter than 8 of 10
a1b = []
for i, d in enumerate(dims):
    keep = {r["Record ID"] for r in s7 if sum(v for j, v in enumerate(r["_v"]) if j != i) >= 6}
    a1b.append({"dropped_dimension": d.replace("QS: ", ""), "retained": len(keep), "shared_with_core": len(keep & core),
                "core_lost": len(core - keep), "newly_retained": len(keep - core), "pct_core_lost": pct(len(core - keep), len(core))})
write("A1_score_drop_one_cut6.csv", a1b)
tech_max = sum(r["QS: Technical Depth"] == "2" for r in s7); rec_max = sum(r["QS: Recency"] == "2" for r in s7)
final_t = {norm(r["Title"]) for r in em}
fin7 = [r for r in s7 if norm(r["Title"]) in final_t]
sp = [r for r in s7 if "safetyprompts" in norm(r["Title"])]
out["A1"] = {"pool": len(s7), "core": len(core), "final_in_pool": len(fin7), "final_in_pool_core": sum(r["Final Category"] == "Core" for r in fin7),
             "core_not_in_final": sum(r["Final Category"] == "Core" and norm(r["Title"]) not in final_t for r in s7),
             "score_dimension_distribution": {d.replace("QS: ", ""): dict(sorted(collections.Counter(r[d] for r in s7).items())) for d in dims},
             "pct_technical_depth_max": pct(tech_max, len(s7)), "pct_recency_max": pct(rec_max, len(s7)),
             "pct_core_of_pool": pct(len(core), len(s7)), "supporting": len(s7) - len(core),
             "safetyprompts": [{"theme_relevance": r["QS: Theme Relevance"], "total": r["QS: TOTAL"], "category": r["Final Category"]} for r in sp]}

# ---- A3 known-item recovery
sent_titles = {"S01": "evaluatinglargelanguagemodelsforaccuracyincentivizes", "S02": "factecausalityinspired", "S03": "towardsfaithfullyinterpretablenlpsystems",
               "S04": "languagemodelsdontalwayssaywhattheythink", "S05": "measuringfaithfulnessinchainofthought", "S06": "enablinglargelanguagemodelstogeneratetextwithcitations",
               "S07": "ragasautomatedevaluationofretrieval", "S08": "aresanautomatedevaluationframework", "S09": "sufficientcontextanewlens",
               "S10": "holisticevaluationoflanguagemodels", "S11": "measuringwhatmattersconstructvalidity", "S12": "selfcheckgpt",
               "S13": "judgingllmasajudgewithmtbench", "S14": "languagemodelsmostlyknowwhattheyknow"}
raw = {norm(r["Title"]) for r in read(H / "stage1_raw_corpus.csv")}
pool = {norm(r["Title"]) for r in s7}
u2 = json.loads((RES / "search_v2_summary.json").read_text(encoding="utf-8"))
a3 = []
for k, key in sent_titles.items():
    a3.append({"sentinel": k, "in_historical_raw": int(any(t.startswith(key) for t in raw)),
               "in_historical_screened_pool": int(any(t.startswith(key) for t in pool)),
               "in_H77": int(any(t.startswith(key) for t in final_t)),
               "in_U2": int(u2["sentinels"][k]["recovered_in_U2"])})
write("A3_known_item_recovery.csv", a3)
out["A3"] = {k: sum(r[k] for r in a3) for k in ("in_historical_raw", "in_historical_screened_pool", "in_H77", "in_U2")}
out["A3"]["in_any"] = sum(int(r["in_historical_raw"] or r["in_U2"]) for r in a3)
out["A3"]["total"] = len(a3)
out["A3"]["H77_recovered_pct_of_arxiv"] = pct(u2["H77_recovered_in_U2"], u2["H77_with_arxiv_identity"])
out["A3"]["H77_with_arxiv_identity"] = u2["H77_with_arxiv_identity"]
out["A3"]["H77_recovered_in_U2"] = u2["H77_recovered_in_U2"]

# ---- A4-A9 claim support under perturbations
ce = read(DATA / "claim_evidence.csv")
claims = read(DATA / "claims.csv")
values = read(DATA / "results_values.csv")
SUP = {"direct", "indirect", "conceptual"}
def n_direct(rows, code="support_code", flt=lambda r: True):
    return len({r["study_id"] for r in rows if r[code] == "direct" and flt(r)})
table = []
for cl in claims:
    k = cl["claim_id"]; rows = [r for r in ce if r["claim_id"] == k]
    lo = len({r["study_id"] for r in rows if r["support_code"] == "direct" and r["alternative_code"] == "direct"})
    hi = len({r["study_id"] for r in rows if "direct" in (r["support_code"], r["alternative_code"])})
    drows = [r for r in rows if r["support_code"] == "direct"]
    rec = {"claim": k,
           "supporting_studies_any": len({r["study_id"] for r in rows if r["support_code"] in SUP}),
           "direct_all": n_direct(rows),
           "A4_direct_non_preprint": n_direct(rows, flt=lambda r: r["publication_form"] not in ("Preprint", "NA")),
           "A5_direct_full_text": n_direct(rows, flt=lambda r: r["access"] in ("yes", "article text", "full text")),
           "A6_direct_no_comparison_concern": n_direct(rows, flt=lambda r: r["comparison_control_concern"] == "no"),
           "A7_direct_H77_only": n_direct(rows, flt=lambda r: r["set"] == "H77"),
           "A8_direct_min": lo, "A8_direct_max": hi,
           "A9_direct_result_values": sum(1 for r in drows for v in values if v["result_id"] == r["evidence_id"]),
           "contrary_or_conditional": len({r["study_id"] for r in rows if r["support_code"] == "contrary-conditional"})}
    variants = [rec[x] for x in ("direct_all", "A4_direct_non_preprint", "A5_direct_full_text", "A6_direct_no_comparison_concern", "A7_direct_H77_only", "A8_direct_min")]
    if k in ("C1", "C2", "C3", "C4"):
        rec["status"] = "retained" if min(variants) >= 2 else ("fragile (one direct study under some variant)" if min(variants) == 1 else "fragile (no direct study under some variant)")
    else:
        rec["status"] = {"C5": "organising proposal; not tested", "C6": "not assessable; not claimed", "C7": "descriptive within corpus only", "C8": "withdrawn"}[k]
    table.append(rec)
write("A4_A9_claim_support.csv", table)
out["claims"] = table

lex = json.loads((RES / "lexical_screen_summary.json").read_text(encoding="utf-8"))
app = read(DATA / "appraisal.csv")
out["appraisal_n_studies"] = len({a["study_id"] for a in app})
out["appraisal_uncertainty_concern"] = sum(a["domain"] == "uncertainty" and a["judgement"] == "concern" for a in app)
out["appraisal_transfer_concern"] = sum(a["domain"] == "transfer_breadth" and a["judgement"] == "concern" for a in app)
out["lexical"] = {k: lex[k] for k in ("n_screened", "n_unavailable", "term_counts", "term_percent", "any_uncertainty_term", "none_of_uncertainty_terms")}
out["pct_journal_or_conference"] = pct(sum(r["Recorded publication form"] != "Preprint" for r in em), len(em))
out["dates"] = {"historical_search": "2026-05-26", "version2_cutoff": "2026-12-04"}
(RES / "robustness_summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
