"""Author-verification workbook for the AI-assisted evidence tables.

    python -X utf8 12_verification.py build  [--out FILE.xlsx]
    python -X utf8 12_verification.py import FILE.xlsx [--csv FILE.csv] [--dry-run]

`build` writes one blank checklist row for every AI-assisted row in 03_Evidence/data. It never overwrites an
existing workbook and never fills in a verdict, a name or a date.
`import` appends the authors' verdicts to author_verification.csv. It writes nothing if any filled row is
incomplete or if the evidence row has changed since the workbook was built.
"""
import argparse
import csv
import datetime as dt
import hashlib
import os
import pathlib
import sys

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "03_Evidence" / "data"
ARCHIVE = ROOT / "07_Human_Reference" / "0_input" / "LLM"
DEFAULT_XLSX = ROOT / "03_Evidence" / "verification" / "Lagun_author_verification.xlsx"
DEFAULT_CSV = DATA / "author_verification.csv"
CSV_HEADER = ["table", "row_id", "checked_by", "date", "agrees(yes/no)", "correction"]
INPUTS = ["agrees (yes/no)", "correction", "checked_by (blank = Start sheet)", "date (blank = Start sheet)"]


def load(name):
    with open(DATA / f"{name}.csv", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def source_of(study_id, reports):
    """(path of the local source file or None, warning or access note, identifier)."""
    if study_id in NON_STUDY:
        return NON_STUDY[study_id][0], NON_STUDY[study_id][1], ""
    r = reports.get(study_id)
    if not r:
        return None, "no report row", ""
    local = r["local_file"]
    path = None
    if local.startswith("references/"):
        path = ARCHIVE / local
    elif local.startswith("targeted/"):
        path = ROOT / "03_Evidence" / local
    if path is not None and not path.exists():
        path = None
    return path, r["note"], r["identifier"]


NON_STUDY = {
    "NONE": (None, "no evidence is registered for this claim", "Confirm that no study or analysis here tests it."),
    "LEXICAL": (DATA / "lexical_reporting_screen.csv", "automated screen, not a study",
                "Rests on the automated lexical reporting screen (term occurrence, not adequacy)."),
    "U2": (ROOT / "04_Outputs" / "results" / "coverage_summary.json", "coverage audit, not a study",
           "Rests on the coverage audit of the version-2 search."),
}


def sheets():
    """[(sheet title, table name, intro, columns, rows)]; a row is (row_id, study_id, [cell values])."""
    results = load("results")
    byrid = {r["result_id"]: r for r in results}
    studies = load("studies")
    bystudy = {s["study_id"]: s for s in studies}
    claims = {c["claim_id"]: c["claim"] for c in load("claims")}

    def cite(k):
        return bystudy[k]["citation"] if k in bystudy else ""

    out = []

    rows = []
    for r in load("claim_evidence"):
        res = byrid.get(r["evidence_id"])
        if res:
            where = res["locator"]
            reported = f"{res['supports']}\nDoes not support: {res['does_not_support']}"
        elif r["study_id"] in NON_STUDY:
            where = NON_STUDY[r["study_id"]][1]
            reported = NON_STUDY[r["study_id"]][2]
        else:
            where = f"study record ({r['access']})"
            reported = "No extracted result row for this link; read the study."
        rows.append((f"{r['claim_id']}|{r['evidence_id']}|{r['support_code']}", r["study_id"],
                     [r["claim_id"], claims[r["claim_id"]], r["evidence_id"], cite(r["study_id"]), where, reported,
                      r["support_code"], r["alternative_code"], r["reason"], r["access"]]))
    out.append(("1 Claim links", "claim_evidence",
                "Does the study bear on the claim in the way the support code says?",
                [("claim", 7), ("claim text", 36), ("evidence", 9), ("study", 18), ("where to look", 18),
                 ("what the evidence reports", 50), ("support code", 14), ("alternative code", 14),
                 ("reason for code", 34), ("full text used", 11)], rows))

    rows = []
    for r in results:
        rows.append((r["result_id"], r["study_id"],
                     [r["result_id"], cite(r["study_id"]), r["locator"], r["task_data_models"], r["design"],
                      r["comparator"], r["n"], r["uncertainty"], r["supports"], r["does_not_support"]]))
    out.append(("2 Result groups", "results",
                "Do the design, comparator, sample size, uncertainty and both interpretation columns match the source?",
                [("result", 7), ("study", 18), ("where to look", 18), ("task, data, models", 28), ("design", 28),
                 ("comparator", 20), ("n", 18), ("uncertainty", 14), ("supports", 40), ("does not support", 32)], rows))

    rows = []
    for r in sorted(load("results_values"), key=lambda r: r["result_id"]):
        res = byrid[r["result_id"]]
        rid = "|".join(r[k] for k in ("result_id", "dataset", "model", "condition", "metric"))
        rows.append((rid, r["study_id"],
                     [r["result_id"], cite(r["study_id"]), r["pdf_pages"], res["locator"], r["dataset"], r["model"],
                      r["condition"], r["metric"], r["value"]]))
    out.append(("3 Values", "results_values",
                "Is the value the one the source reports for exactly this dataset, model, condition and metric? "
                "A script already found each number on the cited page; it could not check row or column.",
                [("result", 7), ("study", 18), ("PDF page", 9), ("where to look", 18), ("dataset", 22), ("model", 22),
                 ("condition", 22), ("metric", 20), ("value", 11)], rows))

    rows = []
    for r in load("derived_contrasts"):
        res = byrid[r["from_result"]]
        rows.append((r["derived_id"], res["study_id"],
                     [r["derived_id"], r["from_result"], cite(res["study_id"]), res["locator"], r["description"],
                      r["value"]]))
    out.append(("4 Derived numbers", "derived_contrasts",
                "Recompute the number from the source values. Is the comparison it describes a fair one?",
                [("id", 7), ("from result", 9), ("study", 18), ("where to look", 18), ("description", 60),
                 ("value", 11)], rows))

    rows = []
    for r in load("appraisal"):
        rows.append((f"{r['study_id']}|{r['domain']}", r["study_id"],
                     [r["study_id"], cite(r["study_id"]), r["domain"].replace("_", " "), r["judgement"], r["reason"]]))
    out.append(("5 Appraisal", "appraisal",
                "Is the judgement right for this study and domain? Judgements: adequately reported, concern, "
                "unclear, NA. No composite score is formed.",
                [("study id", 11), ("study", 18), ("domain", 20), ("judgement", 19), ("reason", 70)], rows))

    rows = []
    for r in load("study_relations"):
        res = byrid.get(r["evidence_id"])
        rows.append(("|".join(r[k] for k in ("evidence_id", "study_id", "domain", "relation")), r["study_id"],
                     [r["evidence_id"], r["study_id"], cite(r["study_id"]), r["domain"], r["relation"], r["level"],
                      res["locator"] if res else "study record", res["design"] if res else ""]))
    out.append(("6 Relation codes", "study_relations",
                "Does the study's result actually measure this relation? Relations: outcome, artifact, trace, "
                "factual, support, relevance, sufficiency, evidence (dependence), calibration, protocol.",
                [("evidence", 9), ("study id", 11), ("study", 18), ("domain", 16), ("relation", 13), ("level", 18),
                 ("where to look", 18), ("design", 48)], rows))

    rows = []
    for r in studies:
        rows.append((r["study_id"], r["study_id"],
                     [r["study_id"], r["set"], r["citation"], r["title"], r["publication_form"], r["primary_theme"],
                      r["role_v2"]] + [r[k] for k in ("E1_english", "E2_date", "E3_llm", "E4_evaluation_in_scope",
                                                      "E5_object", "E6_full_text")] + [r["eligible_v2"], r["reason"]]))
    out.append(("7 Eligibility", "studies",
                "Are the six eligibility answers, the role and the theme right? E1 English; E2 dated 2017-01-01 to "
                "2026-12-04; E3 concerns an LLM or LLM-based system (or a named conceptual precedent); E4 supplies "
                "in-scope evaluation evidence; E5 identifiable evaluation object; E6 full text recoverable.",
                [("study id", 11), ("set", 6), ("study", 18), ("title", 42), ("form", 14), ("primary theme", 20),
                 ("role", 15), ("E1", 5), ("E2", 5), ("E3", 5), ("E4", 5), ("E5", 5), ("E6", 12), ("eligible", 9),
                 ("reason", 40)], rows))
    return out


def row_hash(values):
    return hashlib.sha256("\x1f".join(str(v) for v in values).encode("utf-8")).hexdigest()[:16]


FONT = Font(name="Arial", size=9)
BOLD = Font(name="Arial", size=9, bold=True)
LINK = Font(name="Arial", size=9, color="0563C1", underline="single")
HEAD_FILL = PatternFill("solid", fgColor="D9E1F2")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
BAD_FILL = PatternFill("solid", fgColor="F4B6B6")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def put(ws, r, c, value, font=FONT, fill=None):
    cell = ws.cell(row=r, column=c, value=value)
    if isinstance(value, str) and value.startswith("="):
        cell.data_type = "s"  # extracted text is never a formula
    cell.font, cell.alignment, cell.border = font, WRAP, BOX
    if fill:
        cell.fill = fill
    return cell


def build(out):
    out = out.resolve()
    if out.exists():
        sys.exit(f"{out} already exists and may hold verdicts; choose another --out name.")
    out.parent.mkdir(parents=True, exist_ok=True)
    reports = {r["study_id"]: r for r in load("reports")}
    from openpyxl.utils import get_column_letter as col

    wb = openpyxl.Workbook()
    start = wb.active
    start.title = "Start"
    summary = []
    for title, table, intro, columns, rows in sheets():
        ws = wb.create_sheet(title)
        heads = [c[0] for c in columns] + ["open source", "source note"] + INPUTS + ["row_key", "row_hash"]
        widths = [c[1] for c in columns] + [12, 22, 12, 34, 16, 14, 10, 10]
        ws.cell(row=1, column=1, value=intro).font = BOLD
        for i, (h, w) in enumerate(zip(heads, widths), 1):
            put(ws, 2, i, h, BOLD, INPUT_FILL if h in INPUTS else HEAD_FILL)
            ws.column_dimensions[col(i)].width = w
        n_content = len(columns)
        first_input = n_content + 3
        for r, (rid, study, values) in enumerate(rows, 3):
            for c, v in enumerate(values, 1):
                put(ws, r, c, v)
            path, note, identifier = source_of(study, reports)
            link = put(ws, r, n_content + 1, "", LINK)
            if path is not None:
                link.value = path.name
                link.hyperlink = os.path.relpath(path, out.parent).replace("\\", "/")
            elif identifier.startswith("http"):
                link.value = "online"
                link.hyperlink = identifier
            else:
                link.value, link.font = "no file", FONT
            if path is not None and path.suffix == ".txt" and identifier.startswith("http"):
                note = f"{note}: {identifier}"
            put(ws, r, n_content + 2, note)
            for c in range(first_input, first_input + len(INPUTS)):
                put(ws, r, c, None, FONT, INPUT_FILL)
            ws.cell(row=r, column=first_input + 3).number_format = "yyyy-mm-dd"
            put(ws, r, first_input + 4, rid)
            put(ws, r, first_input + 5, row_hash(values))
        last = len(rows) + 2
        agree, corr = col(first_input), col(first_input + 1)
        dv = DataValidation(type="list", formula1='"yes,no"', allow_blank=True, showErrorMessage=True,
                            errorTitle="yes or no", error="Enter yes or no, or leave blank.")
        ws.add_data_validation(dv)
        dv.add(f"{agree}3:{agree}{last}")
        ws.conditional_formatting.add(
            f"{corr}3:{corr}{last}", FormulaRule(formula=[f'AND(${agree}3="no",${corr}3="")'], fill=BAD_FILL))
        ws.column_dimensions[col(first_input + 4)].hidden = True
        ws.column_dimensions[col(first_input + 5)].hidden = True
        ws.freeze_panes = "B3"
        ws.auto_filter.ref = f"A2:{col(first_input + 3)}{last}"
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = "2:2"
        summary.append((title, last, agree, corr))

    for c, w in zip("ABCDEF", (26, 16, 12, 12, 20, 24)):
        start.column_dimensions[c].width = w

    def line(r, text, font=FONT):
        start.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        cell = start.cell(row=r, column=1, value=text)
        cell.font, cell.alignment = font, WRAP
        start.row_dimensions[r].height = 15 * max(1, -(-len(text) // 105))

    line(1, "Author verification of the AI-assisted evidence tables", Font(name="Arial", size=13, bold=True))
    line(2, "The rows in this workbook were extracted or coded by an AI assistant in one pass. Nothing here has been "
            "verified. Check each row against the source itself (the 'open source' column), not against this sheet.")
    put(start, 4, 1, "Your name", BOLD)
    put(start, 4, 2, None, FONT, INPUT_FILL)
    put(start, 5, 1, "Date of checking", BOLD)
    put(start, 5, 2, None, FONT, INPUT_FILL).number_format = "yyyy-mm-dd"
    line(7, "Fill only the yellow cells. 'agrees' = yes if every shown field is right; no if anything is wrong, "
            "and then say what is wrong and what it should be in 'correction' (the cell turns red until you do). "
            "Leave a row blank if you did not check it. Use one copy of the workbook per author.")
    line(8, "Work in sheet order: claim links decide which claims are retained or fragile, then results, values and "
            "codes. Source links open only when the workbook stays inside the project folder.")
    line(9, "This is verification by the authors. It is not independent duplicate extraction, gives no inter-rater "
            "statistic and does not validate the framework; the manuscript's statements on those stay as they are.")

    put(start, 11, 1, "Example (not imported)", BOLD, HEAD_FILL)
    for i, h in enumerate(["value shown", "agrees (yes/no)", "correction"], 2):
        put(start, 11, i, h, BOLD, HEAD_FILL)
    start.merge_cells("D11:F11")
    for r, ex in ((12, ("57.0", "yes", "")), (13, ("57.0", "no", "source says 75.0 (same table row)"))):
        put(start, r, 1, "invented example")
        for i, v in enumerate(ex, 2):
            put(start, r, i, v)
        start.merge_cells(start_row=r, start_column=4, end_row=r, end_column=6)
        start.row_dimensions[r].height = 26

    for i, h in enumerate(["Progress by sheet", "rows", "checked", "answered no", "'no' without correction",
                           "still to check"], 1):
        put(start, 15, i, h, BOLD, HEAD_FILL)
    r = 15
    for r, (title, last, agree, corr) in enumerate(summary, 16):
        a, k = f"'{title}'!{agree}3:{agree}{last}", f"'{title}'!{corr}3:{corr}{last}"
        put(start, r, 1, title)
        start.cell(row=r, column=2, value=f"=COUNTA('{title}'!A3:A{last})")
        start.cell(row=r, column=3, value=f'=COUNTIF({a},"yes")+COUNTIF({a},"no")')
        start.cell(row=r, column=4, value=f'=COUNTIF({a},"no")')
        start.cell(row=r, column=5, value=f'=COUNTIFS({a},"no",{k},"")')
        start.cell(row=r, column=6, value=f"=B{r}-C{r}")
    total = r + 1
    put(start, total, 1, "Total", BOLD)
    for i, letter in enumerate("BCDEF", 2):
        start.cell(row=total, column=i, value=f"=SUM({letter}16:{letter}{r})")
    for row in start.iter_rows(min_row=16, max_row=total, min_col=2, max_col=6):
        for cell in row:
            cell.font, cell.border = (BOLD if cell.row == total else FONT), BOX
    line(total + 2, "When done, run from 02_Code:  python -X utf8 12_verification.py import <this file>   "
                    "(add --dry-run first). It appends your verdicts to 03_Evidence/data/author_verification.csv "
                    "and changes no evidence table.")
    start.page_setup.fitToWidth, start.page_setup.fitToHeight = 1, 0
    start.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(out)
    for title, last, *_ in summary:
        print(f"{title}: {last - 2} rows")
    print(f"total {sum(s[1] - 2 for s in summary)} rows -> {out}")


def as_date(value):
    if isinstance(value, (dt.datetime, dt.date)):
        return value.strftime("%Y-%m-%d")
    text = str(value or "").strip()
    if not text:
        return ""
    try:
        return dt.datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def import_(xlsx, target, dry_run):
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    name0 = str(wb["Start"]["B4"].value or "").strip()
    date0 = wb["Start"]["B5"].value
    new, errors, blank = [], [], 0
    for title, table, _intro, columns, rows in sheets():
        current = {}
        for rid, _study, values in rows:
            current[rid] = row_hash(values)
        ws = wb[title]
        head = {c.value: c.column for c in ws[2]}
        for r in range(3, ws.max_row + 1):
            def get(h):
                return ws.cell(row=r, column=head[h]).value
            verdict = str(get(INPUTS[0]) or "").strip().lower()
            correction = str(get(INPUTS[1]) or "").strip()
            if not verdict:
                if correction:
                    errors.append(f"{title} row {r}: correction without yes/no")
                blank += 1
                continue
            rid = str(get("row_key") or "")
            who = str(get(INPUTS[2]) or "").strip() or name0
            when = as_date(get(INPUTS[3]) or date0)
            where = f"{title} row {r} ({rid})"
            if verdict not in ("yes", "no"):
                errors.append(f"{where}: verdict must be yes or no, found {verdict!r}")
            if verdict == "no" and not correction:
                errors.append(f"{where}: 'no' needs a correction")
            if not who:
                errors.append(f"{where}: no name (row or Start!B4)")
            if not when:
                errors.append(f"{where}: date missing or not YYYY-MM-DD (row or Start!B5)")
            # the hash is taken from the cells as they are now, so edited content or changed data is refused
            shown = ["" if (v := ws.cell(row=r, column=c).value) is None else v for c in range(1, len(columns) + 1)]
            if rid not in current or current[rid] != str(get("row_hash")) or current[rid] != row_hash(shown):
                errors.append(f"{where}: evidence row or shown content differs from the current data; rebuild")
            new.append([table, rid, who, when or "", verdict, correction])
    if errors:
        print("\n".join(errors[:40]))
        sys.exit(f"{len(errors)} problem(s); nothing written.")
    old = []
    if target.exists():
        with open(target, encoding="utf-8-sig", newline="") as fh:
            old = list(csv.reader(fh))
        if old and old[0] != CSV_HEADER:
            sys.exit(f"unexpected header in {target}; nothing written.")
    add = [row for row in new if row not in old]
    print(f"filled rows {len(new)}, blank rows {blank}, new entries {len(add)}, "
          f"answered no {sum(row[4] == 'no' for row in add)}")
    if dry_run or not add:
        print("nothing written.")
        return
    with open(target, "a", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        if not old:
            w.writerow(CSV_HEADER)
        w.writerows(add)
    print(f"appended to {target}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", type=pathlib.Path, default=DEFAULT_XLSX)
    i = sub.add_parser("import")
    i.add_argument("xlsx", type=pathlib.Path)
    i.add_argument("--csv", type=pathlib.Path, default=DEFAULT_CSV)
    i.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    build(a.out) if a.cmd == "build" else import_(a.xlsx, a.csv, a.dry_run)
