#!/usr/bin/env python3
"""Study-to-construct matrix: which evidence relations each extracted result group measures, aggregated to distinct
studies per domain. The relation codes below were assigned by hand (AI-assisted, one pass, author verification
pending). A study counts for a relation if at least one of its result groups measures it.

Outputs: 03_Evidence/data/study_relations.csv, 04_Outputs/results/coverage_summary.json,
01_Paper/figure/fig_coverage.pdf, 01_Paper/tables/sup_relations.tex
"""
import collections, csv, json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES, DATA = ROOT / "04_Outputs" / "results", ROOT / "03_Evidence" / "data"
PAPER = ROOT / "01_Paper"

RELATIONS = [("outcome", "Outcome\ncorrectness"), ("artifact", "Artifact\ncorrectness"), ("trace", "Trace\ndependence"),
             ("factual", "Factual\ncorrectness"), ("support", "Source\nsupport"), ("relevance", "Relevance"),
             ("sufficiency", "Sufficiency"), ("evidence", "Evidence\ndependence"), ("calibration", "Calibration or\nuncertainty"),
             ("protocol", "Protocol or\nevaluator\nsensitivity")]

# result group (or evidence id) -> relations measured
CODES = {
    "R01": ["outcome"], "R02": ["outcome"], "R03": ["outcome"], "R04": ["outcome", "evidence"],
    "R05": ["relevance", "outcome"], "R06": ["outcome", "sufficiency", "protocol"], "R07": ["factual"],
    "R08": ["factual"], "R09": ["calibration", "evidence"], "R10": ["calibration", "outcome"], "R11": ["support"],
    "R12": ["outcome", "protocol"], "R13": ["outcome", "protocol"], "R14": ["outcome", "protocol"], "R15": ["outcome"],
    "R16": ["outcome"], "R17": ["outcome", "protocol"], "R18": ["outcome", "protocol"], "R19": ["outcome", "factual"],
    "R20": ["support"], "R21": ["outcome", "protocol"], "R22": ["outcome", "factual", "support"],
    "R23": ["outcome", "calibration"], "R24": ["outcome", "protocol"], "R25": ["outcome"],
    "R26": ["outcome", "relevance"], "R27": ["outcome", "evidence"], "R28": ["relevance"], "R29": ["factual"],
    "R30": ["artifact"], "T01": ["outcome", "calibration", "protocol"], "T04": ["outcome", "trace"],
    "T05": ["outcome", "trace"], "S02": ["trace"], "T06": ["factual", "support"], "T09": ["outcome", "sufficiency"],
    "T10": ["outcome", "calibration", "protocol"], "T11": ["protocol"], "T13": ["protocol"],
}
EXTRA_STUDY = {"S02": "S02"}
DOMAIN_T = {"S01": "Factuality and hallucination", "S02": "Reasoning", "S04": "Reasoning", "S05": "Reasoning",
            "S06": "Factuality and hallucination", "S09": "RAG and evidence grounding", "S10": "Evaluation",
            "S11": "Evaluation", "S13": "Evaluation"}
DOMAINS = ["Reasoning", "Factuality and hallucination", "Evaluation", "RAG and evidence grounding"]
THEME = {"Reasoning": "Reasoning", "Factuality/hallucination": "Factuality and hallucination", "Evaluation": "Evaluation",
         "RAG/evidence grounding": "RAG and evidence grounding"}


def read(p):
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


results = {r["result_id"]: r for r in read(DATA / "results.csv")}
studies = {r["study_id"]: r for r in read(DATA / "studies.csv")}
assert set(results) <= set(CODES), sorted(set(results) - set(CODES))
rows = []
for eid, rels in CODES.items():
    sid = results[eid]["study_id"] if eid in results else EXTRA_STUDY[eid]
    sset = "H77" if sid.startswith("FINAL") else "T"
    dom = THEME[studies[sid]["primary_theme"]] if sset == "H77" else DOMAIN_T[sid]
    for rel in rels:
        rows.append({"evidence_id": eid, "study_id": sid, "set": sset, "domain": dom, "relation": rel,
                     "level": "extracted result" if eid in results else "claim evidence only"})
with open(DATA / "study_relations.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

cell = collections.defaultdict(set)
dom_studies = collections.defaultdict(set)
for r in rows:
    cell[(r["domain"], r["relation"], r["set"])].add(r["study_id"])
    dom_studies[(r["domain"], r["set"])].add(r["study_id"])
summary = {"denominators": {d: {"H77": len(dom_studies[(d, "H77")]), "T": len(dom_studies[(d, "T")])} for d in DOMAINS},
           "cells": {d: {k: {"H77": len(cell[(d, k, "H77")]), "T": len(cell[(d, k, "T")])} for k, _ in RELATIONS} for d in DOMAINS}}
tot = {k: {s: len({r["study_id"] for r in rows if r["relation"] == k and r["set"] == s}) for s in ("H77", "T")} for k, _ in RELATIONS}
summary["totals"] = tot
summary["n_studies"] = {s: len({r["study_id"] for r in rows if r["set"] == s}) for s in ("H77", "T")}
summary["empty_cells"] = sum(1 for d in DOMAINS for k, _ in RELATIONS if not (cell[(d, k, "H77")] | cell[(d, k, "T")]))
summary["total_cells"] = len(DOMAINS) * len(RELATIONS)
(RES / "coverage_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

# figure
matplotlib.rcParams.update({"font.family": "Arial", "font.size": 6.5, "pdf.fonttype": 42, "ps.fonttype": 42,
                            "axes.linewidth": 0.5, "savefig.dpi": 300})
M = [[(len(cell[(d, k, "H77")]) + len(cell[(d, k, "T")])) / max(1, len(dom_studies[(d, "H77")]) + len(dom_studies[(d, "T")]))
      for k, _ in RELATIONS] for d in DOMAINS]
fig, ax = plt.subplots(figsize=(5.0, 1.9))
cmap = LinearSegmentedColormap.from_list("b", ["#FFFFFF", "#0072B2"])
ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto")
for i, d in enumerate(DOMAINS):
    for j, (k, _) in enumerate(RELATIONS):
        h, t = len(cell[(d, k, "H77")]), len(cell[(d, k, "T")])
        txt = "0" if not (h or t) else (f"{h}+{t}" if t else f"{h}")
        ax.text(j, i, txt, ha="center", va="center", fontsize=6, color="white" if M[i][j] > 0.55 else "black")
ax.set_xticks(range(len(RELATIONS))); ax.set_xticklabels([l for _, l in RELATIONS], fontsize=5.5, rotation=45, ha="right", rotation_mode="anchor")
ax.set_yticks(range(len(DOMAINS)))
ax.set_yticklabels([f"{d} ({len(dom_studies[(d, 'H77')])}+{len(dom_studies[(d, 'T')])})" for d in DOMAINS], fontsize=6)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(length=0)
for d in (PAPER / "figure", RES / "figures"):
    fig.savefig(d / "fig_coverage.pdf", bbox_inches="tight", pad_inches=0.02)
fig.savefig(RES / "figures" / "fig_coverage.png", bbox_inches="tight", pad_inches=0.02, dpi=220)

# supplement table: study x relations
keys = {r["study_id"]: r["citekey"] for r in read(DATA / "study_citekeys.csv")}
keys.update({"S01": "kalai2026evaluating", "S02": "sun2026facte", "S04": "turpin2023language", "S05": "lanham2023measuring",
             "S06": "gao2023alce", "S09": "joren2025sufficient", "S10": "liang2022helm", "S11": "bean2025measuring",
             "S13": "zheng2023judging"})
by = collections.OrderedDict()
for r in sorted(rows, key=lambda r: (DOMAINS.index(r["domain"]), r["study_id"])):
    by.setdefault((r["domain"], r["study_id"]), set()).add(r["relation"])
lab = {k: l.replace("\n", " ") for k, l in RELATIONS}
lines = [r"{\scriptsize\begin{longtable}{>{\raggedright\arraybackslash}p{3.4cm}>{\raggedright\arraybackslash}p{2.4cm}>{\raggedright\arraybackslash}p{9.0cm}}",
         r"\caption{Study-to-construct matrix: relations measured by each study with an extracted or claim-linked result.}\label{s:relations}\\",
         r"\toprule", r"Domain & Study & Relations measured\\", r"\midrule\endfirsthead", r"\toprule", r"Domain & Study & Relations measured\\", r"\midrule\endhead"]
for (d, sid), rels in by.items():
    lines.append(f"{d} & {sid} \\cite{{{keys[sid]}}} & " + "; ".join(lab[k].lower() for k, _ in RELATIONS if k in rels) + r"\\")
lines += [r"\bottomrule", r"\end{longtable}}"]
(PAPER / "tables" / "sup_relations.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps(summary, indent=1)[:3000])
