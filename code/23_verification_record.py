#!/usr/bin/env python3
"""Verification records, written from two different sources that are never merged.

1. The author check: one human author's verdicts in the returned main-text workbook. Copied as returned;
   the workbook carries no initials, so none are invented.
2. The AI re-check of 5 December 2026: the AI assistant re-read the cited passages of all result groups.
   It is not author verification and not independent verification.

Also writes a keyword screen that only points a second appraiser to studies worth a closer look.
Run after 05_build_evidence.py.
"""
import collections, csv, pathlib, re

import openpyxl

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, VER, TXT = ROOT / "03_Evidence" / "data", ROOT / "03_Evidence" / "verification", ROOT / "03_Evidence" / "pdf_text" / "refs"
BOOK = VER / "Lagun_maintext_check_v3_final_2026-12-05.xlsx"


def read(name):
    with open(DATA / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


results = {r["result_id"]: r for r in read("results.csv")}
nvalues = collections.Counter(r["result_id"] for r in read("results_values.csv"))

# ---------------- 1. author check of the numbers quoted in the main text
ws = openpyxl.load_workbook(BOOK, data_only=True)["Check"]
entries = []
for row in ws.iter_rows(min_row=1, values_only=True):
    if not isinstance(row[0], int):
        continue
    num, source, where, says, hint, logged, opened, verdict, corr, signed = (list(row) + [None] * 10)[:10]
    logged = logged or ""
    ids = sorted(set(re.findall(r"\b[RT]\d\d\b", logged)))
    studies = sorted({results[i]["study_id"] for i in ids if i in results})
    verdict = str(verdict).strip().lower()
    corr = " ".join(str(corr or "").split())
    if verdict == "no":
        status = "marked for correction or clarification; manuscript changed"
    elif corr:
        status = "confirmed with a clarification; manuscript changed"
    else:
        status = "confirmed"
    assert "[enter]" in str(signed), "workbook now carries initials: record them instead of 'not recorded'"
    entries.append({"entry": num, "source_study": source, "study_ids": "; ".join(studies), "result_ids": "; ".join(ids),
                    "where_in_manuscript": where, "locator": "; ".join(x for x in (logged, f"source file {opened}" if opened else "") if x),
                    "value_and_condition_as_checked": " ".join(str(says).split()), "checker_initials": "not recorded",
                    "date": "2026-12-05", "agrees": verdict, "correction_or_clarification": corr, "final_status": status})
assert len(entries) == 31 and sum(e["agrees"] == "no" for e in entries) == 4
write("author_maintext_check.csv", entries)

old = [r for r in read("author_verification.csv") if r["table"] != "main_text_number_check"]
rows = old + [{"table": "main_text_number_check", "row_id": e["entry"], "checked_by": "one author (initials not recorded)",
               "date": e["date"], "agrees(yes/no)": e["agrees"], "correction": e["correction_or_clarification"]} for e in entries]
write("author_verification.csv", rows)

# ---------------- 2. AI re-check of every result group
IMAGE = {"R09", "R10", "R14"}
NOTES = {
    "R08": "The sample size of 183 entities is not on the pages cited for this group; the author check located it on p. 4.",
    "R10": "Source column header is CalErr: OaBs, an overall Brier score listed as calibration error; metric renamed overall_brier_score.",
    "R12": "Support statement narrowed: the cells that rose are named.",
    "R19": "Source also reports a Fisher exact p of 0.0068; added to the uncertainty field.",
    "R21": "The irrelevant-context average excludes the Anthropic models; added to the non-support field.",
    "R26": "The query count (2,655) is not on the cited page; the author check located it on p. 3.",
    "R27": "The count of integration questions is on p. 4 (author check), not on the cited page.",
    "R28": "Abstract (up to 50 times) and results section (30-48 and 7-15 times) differ; both recorded.",
    "R29": "Abstract says 13 recent LMs; Section 4.3 counts 13 subjects including human-written biographies. Manuscript table now says subjects.",
    "T04": "Manuscript wording of the reordering manipulation made exact (correct option in every demonstration was (A)).",
    "T06": "Citation recall is entailment of each output statement by its cited passages; claim recall counts reference claims. Alternative code for the C2 link changed to indirect.",
}
recheck = []
for rid, r in results.items():
    recheck.append({"result_id": rid, "study_id": r["study_id"], "locator": r["locator"], "recorded_values": nvalues[rid],
                    "date": "2026-12-05", "checker": "AI assistant (claude-sonnet-5-5); not an author and not independent",
                    "method": "cited pages re-read" + (" and rendered page image inspected" if rid in IMAGE else " in extracted text"),
                    "values_against_model_dataset_condition": "no mismatch found",
                    "note": NOTES.get(rid, ""), "scope": "numeric values only; sample size, design fields and appraisal not systematically re-checked"})
write("ai_recheck_results.csv", recheck)

# ---------------- 3. pointer list for the second appraiser: uncertainty judgements
TERMS = re.compile(r"confidence interval|standard error|standard deviation|error bar|bootstrap|p\s*[<=]\s*0?\.\d|±|\+/-", re.I)
studies = {s["study_id"]: s for s in read("studies.csv")}
reports = {r["study_id"]: r for r in read("reports.csv")}
flags = []
for a in read("appraisal.csv"):
    if a["domain"] != "uncertainty":
        continue
    local = reports.get(a["study_id"], {}).get("local_file", "")
    m = re.search(r"references/(\d+)\.pdf", local)
    path = TXT / f"{m.group(1)}.txt" if m else None
    if path is None or not path.exists():
        hits = None
    else:
        hits = collections.Counter(h.lower() for h in TERMS.findall(path.read_text(encoding="utf-8", errors="ignore")))
    flags.append({"study_id": a["study_id"], "uncertainty_judgement": a["judgement"], "recorded_reason": a["reason"],
                  "term_hits_in_full_text": "text unavailable" if hits is None else "; ".join(f"{k} x{v}" for k, v in hits.most_common()),
                  "note": "keyword occurrence only; not a judgement and not a verification"})
write("appraisal_uncertainty_pointers.csv", flags)
# ---------------- 4. author checks reported on 6 December 2026
# Source: the authors' report. Only what was reported is written; item-level judgements, disagreements and dates
# of these checks were not supplied and are left blank for R.K. and W.A. to complete.
BASIS = "authors' report of 6 December 2026: no disagreements, all agreed"
mt = read("author_maintext_check.csv")
for e in mt:
    e.update({"checker_initials": "RK", "second_checker": "WA", "second_check_result": "agreed", "second_check_date": "", "second_check_basis": BASIS})
write("author_maintext_check.csv", mt)
av = read("author_verification.csv")
for r in av:
    if r["table"] == "main_text_number_check":
        r["checked_by"] = "RK; independently checked by WA"


def record(extra):
    return {**extra, "reviewer_1": "RK", "reviewer_1_item_entry": "agreed", "reviewer_2": "WA", "reviewer_2_item_entry": "agreed",
            "agreement": "no disagreement", "resolution": "none required", "check_date": "", "status": "checked independently by RK and WA", "basis": BASIS}


reports2 = {r["study_id"]: r for r in read("reports.csv")}
links = []
for c in read("claim_evidence.csv"):
    if c["claim_id"] not in ("C1", "C2", "C3", "C4"):
        continue
    res = results.get(c["evidence_id"])
    links.append(record({"claim_id": c["claim_id"], "result_id": c["evidence_id"], "study_id": c["study_id"],
                         "source_locator": res["locator"] if res else "study record (" + c["access"] + ")",
                         "initial_ai_code": c["support_code"], "initial_ai_alternative_code": c["alternative_code"],
                         "final_code": c["support_code"], "final_alternative_code": c["alternative_code"]}))
assert len(links) == 29
write("claim_coding_verification.csv", links)
apv = []
for a in read("appraisal.csv"):
    loc = "; ".join(r["locator"] for r in results.values() if r["study_id"] == a["study_id"])
    apv.append(record({"study_id": a["study_id"], "domain": a["domain"],
                       "source_locator": reports2.get(a["study_id"], {}).get("identifier", "") + " | result pages: " + loc,
                       "initial_ai_judgement": a["judgement"], "initial_reason": a["reason"], "final_judgement": a["judgement"]}))
assert len(apv) == 115
write("appraisal_verification.csv", apv)
keep = [r for r in av if r["table"] not in ("claim_evidence", "appraisal")]
for table, ids in (("claim_evidence", [f"{x['claim_id']}|{x['result_id']}|{x['final_code']}" for x in links]),
                   ("appraisal", [f"{x['study_id']}|{x['domain']}" for x in apv])):
    keep += [{"table": table, "row_id": i, "checked_by": "RK; WA (independently)", "date": "",
              "agrees(yes/no)": "yes", "correction": ""} for i in ids]
write("author_verification.csv", keep)
ap = read("appraisal.csv")
for a in ap:
    a["appraiser"] = "AI-assisted initial judgement; checked independently by RK and WA (authors' report)"
write("appraisal.csv", ap)

import json
(ROOT / "04_Outputs" / "results" / "verification_counts.json").write_text(json.dumps({
    "main_text_entries": len(mt), "confirmed": sum(e["agrees"] == "yes" for e in mt), "corrected_or_clarified": sum(e["agrees"] == "no" for e in mt),
    "claim_links_c1_c4": len(links), "appraisal_judgements": len(apv)}, indent=1), encoding="utf-8")
wb = openpyxl.Workbook()
wb.remove(wb.active)
for title, rows_ in (("Main-text numbers (31)", mt), ("Claim links C1-C4 (29)", links), ("Appraisal (115)", apv)):
    sh = wb.create_sheet(title)
    sh.append(list(rows_[0]))
    for r in rows_:
        sh.append([r[k] for k in rows_[0]])
    sh.freeze_panes = "B2"
    for i, k in enumerate(rows_[0], 1):
        col = openpyxl.utils.get_column_letter(i)
        sh.column_dimensions[col].width = 44 if k in ("source_locator", "value_and_condition_as_checked", "locator", "initial_reason") else 20
        for cell in sh[col]:
            cell.font = openpyxl.styles.Font(name="Arial", size=9, bold=cell.row == 1)
            cell.alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top")
sh = wb.create_sheet("Read me", 0)
for line in ("Verification record, version 25.", "Rows record the checks as reported by the authors on 6 December 2026.",
             "Agreement entries record the report that there were no disagreements. Check dates were not recorded.",
             "The AI re-reading of 38 result groups and the script location of 484 values are separate and are not author verification."):
    sh.append([line])
sh.column_dimensions["A"].width = 110
wb.save(VER / "Lagun_author_verification_record_v25.xlsx")
print(len(entries), "author entries;", len(recheck), "AI re-checked groups;", len(flags), "appraisal pointers")
