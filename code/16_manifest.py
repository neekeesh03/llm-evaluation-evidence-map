"""Write archive_manifest.csv: release, path, bytes, date and SHA-256 of the review package files."""
import csv
import datetime as dt
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKIP = {".aux", ".log", ".out", ".toc", ".pyc"}
HISTORICAL = ("03_Evidence/screening_historical/", "03_Evidence/historical_supplement/",
              "03_Evidence/data/evidence_map_77_historical.csv")
UNUSED = ("03_Evidence/llm_review/", "03_Evidence/protocol/LLM_REVIEW_PROTOCOL_v3", "02_Code/13_", "02_Code/14_",
          "02_Code/15_", "01_Paper/availability_draft.md")


def release(rel):
    if rel.startswith(HISTORICAL):
        return "historical"
    if rel.startswith(UNUSED):
        return "not used in the manuscript"
    return "revision 2026-12-04"


def main():
    rows = []
    for top in ("01_Paper", "02_Code", "03_Evidence", "04_Outputs", "requirements.txt", "README.md"):
        base = ROOT / top
        for f in [base] if base.is_file() else sorted(base.rglob("*")):
            if not f.is_file() or f.suffix in SKIP:
                continue
            rel = f.relative_to(ROOT).as_posix()
            rows.append([release(rel), rel, f.stat().st_size,
                         dt.date.fromtimestamp(f.stat().st_mtime).isoformat(),
                         hashlib.sha256(f.read_bytes()).hexdigest()])
    with open(ROOT / "archive_manifest.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["release", "path", "bytes", "modified", "sha256"])
        w.writerows(rows)
    print(len(rows), "files", {k: sum(r[0] == k for r in rows) for k in {r[0] for r in rows}})


if __name__ == "__main__":
    main()
