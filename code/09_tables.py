#!/usr/bin/env python3
"""Generate LaTeX tables (main paper and supplement) from the results and data files."""
import csv, json, pathlib, re, collections
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, RES = ROOT / "03_Evidence" / "data", ROOT / "04_Outputs" / "results"
TAB = ROOT / "01_Paper" / "tables"; TAB.mkdir(parents=True, exist_ok=True)
def read(p):
    with open(p, encoding="utf-8") as fh: return list(csv.DictReader(fh))
def esc(s):
    s = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("$", r"\$"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(a, b)
    return s.replace("≥", r"$\geq$").replace("→", r"$\rightarrow$").replace("—", "---").replace("–", "--").replace("’", "'").replace("‐", "-").replace("−", "$-$")
rob = json.loads((RES / "robustness_summary.json").read_text(encoding="utf-8"))
u2 = json.loads((RES / "search_v2_summary.json").read_text(encoding="utf-8"))
keys = {r["study_id"]: r["citekey"] for r in read(DATA / "study_citekeys.csv")}
keys.update({"FINAL-043": "arogyasami2026mitigating", "FINAL-066": "vaswani2017attention"})
T = {r["study_id"]: r["citation"] for r in read(DATA / "studies.csv") if r["set"] == "T"}
keys.update(T)
def cite(sid): return r"\cite{%s}" % keys[sid]
def w(name, text): (TAB / name).write_text(text, encoding="utf-8")

# ---- corpus profile
prof = read(RES / "tables" / "corpus_profile.csv")
lab = {"Reasoning": "Reasoning", "Factuality/hallucination": "Factuality and hallucination", "Evaluation": "Evaluation",
       "RAG/evidence grounding": "RAG and evidence grounding", "Background/evolution": "Background", "Supporting/cross-cutting": "Supporting"}
order = list(lab)
roles = collections.defaultdict(collections.Counter)
studies = read(DATA / "studies.csv")
for s in studies:
    if s["set"] == "H77": roles[s["primary_theme"]][s["role_v2"]] += 1
rows = []
P = {r["theme"]: r for r in prof}
for t in order:
    p, c = P[t], roles[t]
    rows.append(f"{lab[t]} & {p['n']} & {p['Journal Article']}/{p['Conference Paper']}/{p['Preprint']} & {p['backward_traced']} & {p['y2023_or_later']} & "
                f"{c['primary-method']}/{c['primary-benchmark']}/{c['primary-empirical']} & {c['secondary']} & {c['background']} \\\\")
tot = lambda k: sum(int(P[t][k]) for t in order)
tc = collections.Counter(); [tc.update(roles[t]) for t in order]
rows.append("\\colrule")
rows.append(f"Total & {tot('n')} & {tot('Journal Article')}/{tot('Conference Paper')}/{tot('Preprint')} & {tot('backward_traced')} & {tot('y2023_or_later')} & "
            f"{tc['primary-method']}/{tc['primary-benchmark']}/{tc['primary-empirical']} & {tc['secondary']} & {tc['background']} \\\\")
w("tab_corpus.tex", "\\begin{tabular}{@{}lcccccccc@{}}\n\\toprule\nPrimary theme & $n$ & J/C/P & Back. & 2023+ & M/B/E & Sec. & Bg.\\\\\n\\colrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n")

# ---- claim support under perturbations
claimtxt = {"C1": "Outcome $\\neq$ faithful trace", "C2": "Correct $\\neq$ source-supported", "C3": "Relevant $\\neq$ sufficient or used",
            "C4": "Protocol score $\\neq$ interpretation beyond protocol", "C5": "Three relations plus validity", "C6": "Workflow aids analysts",
            "C7": "Gaps recur across domains", "C8": "Corpus reflects the field"}
rows = []
for r in rob["claims"]:
    status = {"retained": "retained", "fragile (no direct study under some variant)": "fragile", "fragile (one direct study under some variant)": "fragile"}.get(r["status"], r["status"])
    rows.append(f"{r['claim']} {claimtxt[r['claim']]} & {r['supporting_studies_any']} & {r['direct_all']} & {r['A4_direct_non_preprint']} & {r['A5_direct_full_text']} & "
                f"{r['A6_direct_no_comparison_concern']} & {r['A7_direct_H77_only']} & {r['A8_direct_min']}--{r['A8_direct_max']} & {r['contrary_or_conditional']} & {esc(status)} \\\\")
w("tab_claims.tex", "\\begin{tabular}{@{}p{2.9cm}cccccccc>{\\raggedright\\arraybackslash}p{1.6cm}@{}}\n\\toprule\nClaim & Any & Dir. & NP & FT & NC & H77 & Amb. & Con. & Assessment\\\\\n\\colrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n")

# ---- score drop-one
rows = [f"{esc(r['dropped_dimension'])} & {r['retained']} & {r['shared_with_core']} & {r['core_lost']} & {r['newly_retained']} \\\\" for r in read(RES / "A1_score_drop_one.csv")]
dist = rob["A1"]["score_dimension_distribution"]
rows6 = [f"{r['retained']} & {r['shared_with_core']} & {r['core_lost']} & {r['newly_retained']}" for r in read(RES / "A1_score_drop_one_cut6.csv")]
rows = [r.rstrip("\\ ") + " & " + r6 + " \\\\" for r, r6 in zip(rows, rows6)]
w("tab_a1.tex", "\\begin{tabular}{@{}lcccccccc@{}}\n\\toprule\n & \\multicolumn{4}{c}{Cut: 7 of 8} & \\multicolumn{4}{c}{Cut: 6 of 8}\\\\\nDropped component & Kept & Shared & Lost & New & Kept & Shared & Lost & New\\\\\n\\colrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n")
rows = [f"{esc(d)} & {v.get('0', 0)} & {v.get('1', 0)} & {v.get('2', 0)} \\\\" for d, v in dist.items()]
w("tab_scoredist.tex", "\\begin{tabular}{@{}lccc@{}}\n\\toprule\nHistorical score component & 0 & 1 & 2\\\\\n\\colrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n")

# ---- appraisal summary
app = read(DATA / "appraisal.csv")
domn = [("comparison_control", "Comparison control"), ("sample_size", "Sample size reported"), ("uncertainty", "Uncertainty reported"),
        ("reference_standard", "Reference standard"), ("transfer_breadth", "Transfer breadth")]
rows = []
for k, n in domn:
    c = collections.Counter(a["judgement"] for a in app if a["domain"] == k)
    rows.append(f"{n} & {c['adequately reported']} & {c['concern']} & {c['unclear']} & {c['NA']} \\\\")
w("tab_appraisal.tex", "\\begin{tabular}{@{}lcccc@{}}\n\\toprule\nDomain & Adequately reported & Concern & Unclear & NA\\\\\n\\colrule\n" + "\n".join(rows) + "\n\\botrule\n\\end{tabular}\n")

# ================= supplement tables (longtable)
def long(name, spec, head, rows, caption, label):
    w(name, "{\\scriptsize\\begin{longtable}{" + spec + "}\n\\caption{" + caption + "}\\label{" + label + "}\\\\\n\\toprule\n" + head +
      "\\\\\n\\midrule\n\\endfirsthead\n\\toprule\n" + head + "\\\\\n\\midrule\n\\endhead\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{longtable}}\n")
P_ = lambda c: ">{\\raggedright\\arraybackslash}p{%s}" % c
# queries
from importlib import util
spec = util.spec_from_file_location("s2", ROOT / "02_Code" / "02_search_v2.py"); s2 = util.module_from_spec(spec); spec.loader.exec_module(s2)
rows = [f"{q} & \\texttt{{\\detokenize{{{s2.ARXIV[q]}}}}} & {u2['retrieved_by_query'][q]:,} & {u2['unique_to_query'][q]:,} \\\\" for q in s2.ARXIV]
w("sup_queries.tex", "{\\scriptsize\\begin{longtable}{l" + P_("10.2cm") + "rr}\n\\caption{Version-2 arXiv queries as executed (date filter submittedDate 2017-01-01 to 2026-12-04), records retrieved, and records found by that query only.}\\label{s:queries}\\\\\n\\toprule\nID & Query & Retrieved & Only\\\\\n\\midrule\\endfirsthead\n" +
  "\n".join(f"{q} & {{\\ttfamily {esc(s2.ARXIV[q])}}} & {u2['retrieved_by_query'][q]:,} & {u2['unique_to_query'][q]:,} \\\\[2pt]" for q in s2.ARXIV) + "\n\\bottomrule\n\\end{longtable}}\n")
# corpus list
rows = [f"{s['study_id']} & {esc(s['citation']) if s['set']=='H77' else ''} {cite(s['study_id'])} & {s['year']} & {esc(s['publication_form'])} & {esc(s['primary_theme']).replace('/', '/' + chr(92) + 'allowbreak{}')} & {esc(s['role_v2'])} & {esc(s['eligible_v2'])} \\\\" for s in studies]
long("sup_corpus.tex", "l" + P_("3.4cm") + "r" + P_("1.8cm") + P_("2.7cm") + P_("2.2cm") + P_("1.7cm"), "ID & Study & Year & Form & Theme & Role (v2) & Eligible (v2)", rows,
     "Historical corpus H77 and targeted set T with the version-2 eligibility re-audit.", "s:corpus")
# results register
res = read(DATA / "results.csv")
rows = [f"{r['result_id']} & {cite(r['study_id'])} {esc(r['locator'])} & {esc(r['task_data_models'])}. {esc(r['design'])}; comparator: {esc(r['comparator'])}; $n$: {esc(r['n'])}; uncertainty: {esc(r['uncertainty'])} & {esc(r['supports'])} & {esc(r['does_not_support'])} \\\\[3pt]" for r in res]
long("sup_results.tex", "l" + P_("2.4cm") + P_("5.0cm") + P_("3.2cm") + P_("3.0cm"), "ID & Source and locator & Task, design, comparator, sample, uncertainty & Supports & Does not support", rows,
     "Result register: one row per result group.", "s:results")
vals = read(DATA / "results_values.csv")
words = lambda x: esc(x.replace("_", " "))
rows = [f"{v['result_id']} & {words(v['dataset'])} & {esc(v['model'])} & {words(v['condition'])} & {words(v['metric'])} & {esc(v['value'])} \\\\" for v in vals]
long("sup_values.tex", "l" + P_("2.8cm") + P_("3.4cm") + P_("3.0cm") + P_("3.2cm") + "r", "ID & Dataset & Model or method & Condition & Metric & Value", rows,
     "Extracted values in long format. Each value was found by script in the text of the cited page(s) and then checked by the authors. For R20 the dataset is HaluBench (375-sample holdout test set), extracted as faithfulness\\_test\\_split (kept in the data file); the model is GPT-4o throughout and the condition is the method (baseline, MIPROv2 and BootstrapRS are DSPy settings; RAGAS and DeepEval are comparison frameworks, not DSPy optimizers); the strings as extracted are kept in the data file.", "s:values")
der = read(DATA / "derived_contrasts.csv")
rows = [f"{d['derived_id']} & {d['from_result']} & {esc(d['description'])} & {esc(d['value'])} \\\\" for d in der]
long("sup_derived.tex", "ll" + P_("10cm") + "r", "ID & From & Derived quantity (computed by script) & Value", rows, "Derived contrasts.", "s:derived")
# appraisal full
byst = collections.defaultdict(dict)
for a in app: byst[a["study_id"]][a["domain"]] = a
short = {"adequately reported": "A", "concern": "\\textbf{C}", "unclear": "U", "NA": "NA"}
rows = [f"{sid} {cite(sid)} & " + " & ".join(f"{short[d[k]['judgement']]}: {esc(d[k]['reason'])}" for k, _ in domn) + " \\\\[3pt]" for sid, d in sorted(byst.items())]
long("sup_appraisal.tex", P_("2.1cm") + P_("2.4cm") * 5, "Study & " + " & ".join(n for _, n in domn), rows,
     "Appraisal of studies that contribute a result row (A adequately reported, C concern, U unclear).", "s:appraisal")
# claim-evidence
ce = read(DATA / "claim_evidence.csv")
rows = [f"{r['claim_id']} & {esc(r['evidence_id'])} & {cite(r['study_id']) if r['study_id'] in keys else esc(r['study_id'])} & {esc(r['support_code'])} & {esc(r['alternative_code'])} & {esc(r['reason'])} \\\\" for r in ce]
long("sup_claims.tex", "lll" + P_("2.2cm") + P_("2.2cm") + P_("7cm"), "Claim & Evidence & Study & Support code & If ambiguous & Reason", rows, "Claim--evidence links.", "s:claimev")
# sentinel
a3 = read(RES / "A3_known_item_recovery.csv")
yn = lambda x: "yes" if x == "1" else "no"
rows = [f"{r['sentinel']} & {cite(r['sentinel'])} & {yn(r['in_historical_raw'])} & {yn(r['in_historical_screened_pool'])} & {yn(r['in_H77'])} & {yn(r['in_U2'])} \\\\" for r in a3]
long("sup_sentinel.tex", "llcccc", "ID & Item & Historical raw & Screened pool & H77 & Version-2 arXiv", rows, "Known-item recovery (title match).", "s:sentinel")
# lexical
lex = json.loads((RES / "lexical_screen_summary.json").read_text(encoding="utf-8"))
terms = list(lex["term_counts"])
rows = [f"{esc(k)} & {lex['term_counts'][k]} & {lex['term_percent'][k]} \\\\" for k in terms]
long("sup_lexical.tex", "lrr", "Reporting term group & Full texts containing it (of %d) & \\%%" % lex["n_screened"], rows, "Automated lexical reporting screen over H77 full texts. Occurrence is not adequacy.", "s:lexical")
print("tables written", sorted(p.name for p in TAB.glob("*.tex")))
