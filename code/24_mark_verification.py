"""Mark, in results.csv and results_values.csv, which result groups have an author-checked entry.

Input: 03_Evidence/data/author_maintext_check.csv (the 31 entries quoted in the manuscript, checked by R.K. and
independently by W.A.). A group is marked 'quoted entries checked' if it appears in a checked entry; otherwise
'not author-checked'; the four groups with no quoted entry were checked in full (author_group_check.csv, 6 December 2026). The mark is at result-group level: it does not say that every value in a marked group was checked.
Run after 05_build_evidence.py and 23_verification_record.py; safe to re-run.
"""
import csv
import pathlib
import re

DATA = pathlib.Path(__file__).resolve().parents[1] / "03_Evidence" / "data"
checked = set()
group_checked = set()
row_checked = set()
with open(DATA / "author_row_check.csv", encoding="utf-8-sig", newline="") as fh:
    row_checked.update(r["result_id"] for r in csv.DictReader(fh))
with open(DATA / "author_group_check.csv", encoding="utf-8-sig", newline="") as fh:
    group_checked.update(r["result_id"] for r in csv.DictReader(fh))
with open(DATA / "author_maintext_check.csv", encoding="utf-8-sig", newline="") as fh:
    for r in csv.DictReader(fh):
        checked.update(re.findall(r"[RT]\d+", r["result_ids"]))

R20_FIX = "HaluBench (375-sample holdout test set)"
R20_METHOD = {"baseline": "baseline prompt", "baseline_GPT-4o": "baseline prompt", "baseline_CoT": "unoptimized DSPy chain of thought", "MIPROv2": "MIPROv2 (DSPy optimizer)",
              "BootstrapRS": "BootstrapRS (DSPy optimizer)", "RAGAS": "RAGAS (comparison framework)", "DeepEval": "DeepEval (comparison framework)"}
for name in ("results.csv", "results_values.csv"):
    with open(DATA / name, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if name == "results_values.csv":
        for r in rows:
            r["dataset_as_extracted"] = r.get("dataset_as_extracted") or r["dataset"]
            r["model_as_extracted"] = r.get("model_as_extracted") or r["model"]
            r["condition_as_extracted"] = r.get("condition_as_extracted") or r["condition"]
            if r["result_id"] == "R20" and r["dataset"] == "faithfulness_test_split":
                r["dataset"] = R20_FIX
            if r["result_id"] == "R20":
                m = r["model_as_extracted"] if r["model_as_extracted"] != "GPT-4o" else r["condition_as_extracted"]
                r["model"] = "GPT-4o"
                r["condition"] = R20_METHOD.get(m, m)
    for r in rows:
        r["author_check"] = ("all values of the group checked by authors (see author_group_check.csv)" if r["result_id"] in group_checked else "checked by R.K. and W.A. in separate workbooks dated 6 December 2026 (author_row_check.csv); quoted entries also checked individually (author_maintext_check.csv)" if r["result_id"] in row_checked else "quoted entries checked individually (author_maintext_check.csv); other values of the group located by script, not individually checked by the authors" if r["result_id"] in checked else "not author-checked (no number from this group is quoted in the manuscript)")
        r["author_note"] = ("dataset is HaluBench (375-sample holdout test set); the model is GPT-4o throughout; the condition is the method: baseline prompt, unoptimized DSPy chain of thought, the DSPy optimizers MIPROv2 and BootstrapRS, and the comparison frameworks RAGAS and DeepEval (not DSPy optimizers)" if r["result_id"] == "R20" else "")
    with open(DATA / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n = sum(r["author_check"] .startswith("not author-checked") for r in rows)
    print(name, len(rows), "rows;", n, "marked not author-checked")

# score-cut percentages quoted in the text (8/10 original, 7/8 first drop-one cut, 6/8 second cut)
import json
cuts = {"original_cut_8_of_10_pct": 100 * 8 / 10, "drop_one_cut_7_of_8_pct": 100 * 7 / 8, "second_cut_6_of_8_pct": 100 * 6 / 8}
(DATA.parents[1] / "04_Outputs" / "results" / "score_cut_thresholds.json").write_text(json.dumps(cuts, indent=1), encoding="utf-8")
print(cuts)

# extent of author checking of extracted values (counts quoted in the text)
import collections
_rows = list(csv.DictReader(open(DATA / "results_values.csv", encoding="utf-8")))
_ext = {"extracted_values": len(_rows),
        "checked_by_authors_groups_R20_T10_R24_R25": sum(r["author_check"].startswith("all values") for r in _rows),
        "checked_in_both_workbooks_RK_WA": sum(r["author_check"].startswith("checked by R.K.") for r in _rows),
        "not_individually_checked": sum(not (r["author_check"].startswith("all values") or r["author_check"].startswith("checked by R.K.")) for r in _rows)}
(DATA.parents[1] / "04_Outputs" / "results" / "verification_extent.json").write_text(json.dumps(_ext, indent=1), encoding="utf-8")
print(_ext)
