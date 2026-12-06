#!/usr/bin/env python3
"""Automated lexical reporting screen over the locally extracted full texts of H77 (protocol v2 section 9).
Records whether reporting terms OCCUR. Occurrence is not adequacy; absence of a term is not proof of absence.
"""
import csv, json, pathlib, re, collections
ROOT = pathlib.Path(__file__).resolve().parents[1]
TXT = ROOT / "03_Evidence" / "pdf_text" / "refs"
DATA = ROOT / "03_Evidence" / "data"
RES = ROOT / "04_Outputs" / "results"
MISMATCH = {43}  # local PDF 43 is a different paper than corpus record FINAL-043
TERMS = {
    "interval": r"confidence intervals?|credible intervals?|error bars?|95 ?% ?CIs?|bootstrap(ped|ping)? (resampl\w*|confidence|interval|test)",
    "dispersion": r"standard (deviation|error)s?|±",
    "significance_test": r"p[- ]values?|p ?< ?0\.\d+|significance test|t-test|wilcoxon|mcnemar|chi-square|χ",
    "repeats_or_seeds": r"random seeds?|(three|five|ten|multiple|\d+) (independent )?(runs|trials|seeds)",
    "human_labels": r"human (annotat\w+|evaluat\w+|judg\w+|rater\w*)|annotators?",
    "agreement_stat": r"inter-?(annotator|rater) (agreement|reliability)|cohen'?s? ?(kappa|κ)|fleiss|krippendorff",
    "calibration": r"calibrat\w+|expected calibration error|brier",
    "cost_or_latency": r"latency|inference time|api cost|computational cost|gpu[- ]hours?|token (cost|consumption|usage)|\$ ?\d",
    "code_link": r"github\.com|huggingface\.co|zenodo",
    "limitations": r"\blimitations?\b",
}
em = [r for r in csv.DictReader(open(DATA / "evidence_map_77_historical.csv", encoding="utf-8")) if r["Study ID"].startswith("FINAL-")]
rows = []
for r in em:
    n = int(r["Study ID"][6:])
    rec = {"study_id": r["Study ID"], "theme": r["Primary theme"], "full_text": "yes"}
    f = TXT / f"{n}.txt"
    if n in MISMATCH or not f.exists():
        rec["full_text"] = "no_(local_file_is_a_different_paper)" if n in MISMATCH else "no"
        rec.update({k: "NA" for k in TERMS})
    else:
        s = f.read_text(encoding="utf-8", errors="ignore")
        # drop the reference list so that cited titles do not count
        m = list(re.finditer(r"\n\s*(\d+\.?\s*)?(references|bibliography)\s*\n", s, re.I))
        body = s[: m[-1].start()] if m and m[-1].start() > len(s) * 0.3 else s
        body = re.sub(r"[ \t]+", " ", body)
        rec.update({k: int(bool(re.search(p, body, re.I))) for k, p in TERMS.items()})
    rows.append(rec)
with open(DATA / "lexical_reporting_screen.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
full = [r for r in rows if r["full_text"] == "yes"]
summ = {"n_screened": len(full), "n_unavailable": len(rows) - len(full),
        "term_counts": {k: sum(r[k] for r in full) for k in TERMS},
        "term_percent": {k: round(100 * sum(r[k] for r in full) / len(full), 1) for k in TERMS},
        "any_uncertainty_term": sum(1 for r in full if r["interval"] or r["dispersion"] or r["significance_test"]),
        "none_of_uncertainty_terms": sum(1 for r in full if not (r["interval"] or r["dispersion"] or r["significance_test"]))}
by = collections.defaultdict(list)
for r in full: by[r["theme"]].append(r)
summ["by_theme"] = {t: {"n": len(v), **{k: sum(x[k] for x in v) for k in TERMS},
                        "any_uncertainty_term": sum(1 for x in v if x["interval"] or x["dispersion"] or x["significance_test"])}
                    for t, v in sorted(by.items())}
(RES / "lexical_screen_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
print(json.dumps(summ, indent=1))
