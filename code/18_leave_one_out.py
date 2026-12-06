"""Leave-one-study-out support for claims C1-C4, run after stage 5 (a post hoc addition, deviation D4).

For each claim, remove each linked study in turn, alone and inside each evidence variant, and count the distinct
studies coded 'direct' that remain. Uses the primary codes and, separately, the alternative codes.
Writes 04_Outputs/results/leave_one_study_out.csv and .json.
"""
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, RES = ROOT / "03_Evidence" / "data", ROOT / "04_Outputs" / "results"
VARIANTS = {
    "all links": lambda r: True,
    "no preprints": lambda r: r["publication_form"] != "Preprint",
    "full text only": lambda r: r["access"] in ("yes", "article text", "full text"),
    "no comparison-control concern": lambda r: r["comparison_control_concern"] != "yes",
    "historical corpus only": lambda r: r["set"] == "H77",
}


def main():
    with open(DATA / "claim_evidence.csv", encoding="utf-8-sig", newline="") as fh:
        links = list(csv.DictReader(fh))
    rows, summary = [], {}
    for claim in ("C1", "C2", "C3", "C4"):
        mine = [r for r in links if r["claim_id"] == claim]
        for code in ("support_code", "alternative_code"):
            for name, keep in VARIANTS.items():
                direct = {r["study_id"] for r in mine if keep(r) and r[code] == "direct"}
                worst = len(direct) - 1 if direct else 0
                rows.append({"claim": claim, "coding": code, "variant": name, "direct_studies": len(direct),
                             "minimum_after_removing_one": worst, "two_remain": "yes" if worst >= 2 else "no"})
        summary[claim] = {
            "direct_all_links": next(r["direct_studies"] for r in rows if r["claim"] == claim
                                     and r["coding"] == "support_code" and r["variant"] == "all links"),
            "two_remain_all_links": next(r["two_remain"] for r in rows if r["claim"] == claim
                                         and r["coding"] == "support_code" and r["variant"] == "all links"),
            "variants_failing": [r["variant"] for r in rows if r["claim"] == claim
                                 and r["coding"] == "support_code" and r["two_remain"] == "no"]}
    with open(RES / "leave_one_study_out.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (RES / "leave_one_study_out.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    for r in rows:
        if r["coding"] == "support_code":
            print(r["claim"], r["variant"], r["direct_studies"], r["two_remain"])


if __name__ == "__main__":
    main()
