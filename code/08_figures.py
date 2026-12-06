#!/usr/bin/env python3
"""Vector figures for the manuscript. Every plotted number is read from 04_Outputs/results or 03_Evidence/data.
IJAIT text width is 5 in (127 mm). Arial 5-7 pt; panel labels 8 pt bold lowercase; Wong palette; no gridlines.
"""
import csv, json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES, DATA, FIG = ROOT / "04_Outputs" / "results", ROOT / "03_Evidence" / "data", ROOT / "01_Paper" / "figure"
OUT2 = RES / "figures"; FIG.mkdir(parents=True, exist_ok=True); OUT2.mkdir(parents=True, exist_ok=True)
matplotlib.rcParams.update({"font.family": "Arial", "font.size": 6.5, "pdf.fonttype": 42, "ps.fonttype": 42,
                            "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5, "axes.grid": False,
                            "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300})
W = 5.0
BLACK, ORANGE, SKY, GREEN, YELLOW, BLUE, VERM, PURPLE = "#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"
GREY = "#999999"
def read(p):
    with open(p, encoding="utf-8") as fh: return list(csv.DictReader(fh))
rob = json.loads((RES / "robustness_summary.json").read_text(encoding="utf-8"))
u2 = json.loads((RES / "search_v2_summary.json").read_text(encoding="utf-8"))
ev = json.loads((RES / "evidence_build_summary.json").read_text(encoding="utf-8"))
lex = json.loads((RES / "lexical_screen_summary.json").read_text(encoding="utf-8"))
def save(fig, name):
    for d in (FIG, OUT2):
        fig.savefig(d / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT2 / f"{name}.png", bbox_inches="tight", pad_inches=0.02, dpi=220)
    plt.close(fig)
def canvas(h):
    fig = plt.figure(figsize=(W, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 127); ax.set_ylim(0, h * 25.4); ax.axis("off")
    return fig, ax
def box(ax, x, y, w, h, text, fc="#FFFFFF", ec=BLACK, fs=6.2, bold=False, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=0.6, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.15)
def arrow(ax, x1, y1, x2, y2, ls="-", color=BLACK):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=0.6, color=color, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=6))
def tint(c, a=0.18):
    c = matplotlib.colors.to_rgb(c); return tuple(1 - a * (1 - v) for v in c)

# ---------------- Fig 1 roadmap
fig, ax = canvas(2.15)
rows = [("RQ1 Objects, methods,\ndatasets, references", "studies, tools,\ndatasets tables", "Sections 4–7"),
        ("RQ2 What reported\ncomparisons establish", "results and claim–\nevidence tables", "Sections 4–7, 9"),
        ("RQ3 Conditions that limit\nvalidity and transfer", "appraisal table,\nlexical screen", "Section 8"),
        ("RQ4 Trade-offs and\nresource requirements", "method matrices,\nworkload expressions", "Section 8"),
        ("RQ5 Evidence-bounded\ndecisions; open problems", "derivation log,\nworked cases", "Sections 10–12")]
ax.text(23, 52, "Review question", ha="center", fontsize=7, fontweight="bold")
ax.text(66, 52, "Extraction record", ha="center", fontsize=7, fontweight="bold")
ax.text(108, 52, "Where answered", ha="center", fontsize=7, fontweight="bold")
for i, (a, b, c) in enumerate(rows):
    y = 41.5 - i * 10.2
    box(ax, 2, y, 42, 8.6, a, fc=tint(BLUE)); box(ax, 49, y, 34, 8.6, b); box(ax, 91, y, 34, 8.6, c, fc=tint(GREEN))
    arrow(ax, 44, y + 4.3, 49, y + 4.3); arrow(ax, 83, y + 4.3, 91, y + 4.3)
save(fig, "fig_roadmap")

# ---------------- Fig 2 flow
s = rob["historical_stage_rows"]; a1 = rob["A1"]; n = rob["H77"]
fig, ax = canvas(4.35)
top = 106
ax.text(33, top + 2, "Historical corpus H77 (26 May 2026)", ha="center", fontsize=7, fontweight="bold")
ax.text(104, top + 2, "Version-2 additions (4 Dec 2026)", ha="center", fontsize=7, fontweight="bold")
main = [(f"OpenAlex records\n{s['stage1_raw_corpus']:,}",), (f"After title deduplication\n{s['stage2_deduplicated']:,}",),
        (f"After metadata scope screen\n{s['stage3_include_maybe']:,}",), (f"Relevance-screened pool\n{s['stage7_final_included']:,}",),
        (f"Score ≥ high-priority cut\n{a1['core']}",), (f"Theme-stratified shortlist\n{s['FINAL_CORPUS_82papers']}",),
        (f"OpenAlex-derived studies\n{n['route']['OpenAlex-derived']}",), (f"H77 mapped corpus\n{s['FINAL_CORPUS_CLEAN']}",)]
excl = [f"{s['stage2_duplicates_removed']} duplicate titles", f"{s['stage3_screened'] - s['stage3_include_maybe']} outside LLM scope",
        f"{s['stage5_eligibility'] - s['stage7_final_included']} excluded on metadata\n({rob['historical_stage5_exclusion_codes']['EC9']} no clear contribution,\n{rob['historical_stage5_exclusion_codes']['EC3']} application only)",
        f"{s['stage7_final_included'] - a1['core']} below the score cut", f"{a1['core'] - s['FINAL_CORPUS_82papers']} not shortlisted",
        f"{s['FINAL_CORPUS_82papers'] - n['route']['OpenAlex-derived']} removed in scope\nrefinement"]
ys = [top - 9 - i * 13 for i in range(8)]
for i, (t,) in enumerate(main):
    box(ax, 3, ys[i], 36, 8.4, t, fc=tint(BLUE) if i == 7 else "#FFFFFF", bold=(i == 7))
    if i < 7: arrow(ax, 21, ys[i], 21, ys[i + 1] + 8.4)
for i, t in enumerate(excl):
    ym = (ys[i] + ys[i + 1] + 8.4) / 2
    box(ax, 42, ym - 4.1, 29, 8.2, t, fs=5.6, ec=GREY); arrow(ax, 21, ym, 42, ym, color=GREY)
box(ax, 42, ys[7], 29, 8.4, f"+ {n['route']['Backward citation']} backward-traced\nstudies", fs=5.8, fc=tint(GREEN)); arrow(ax, 42, ys[7] + 4.2, 39, ys[7] + 4.2)
R = 82; WW = 43
box(ax, R, ys[0], WW, 8.4, f"arXiv API, 9 queries\n{u2['query_hits_total']:,} query hits")
box(ax, R, ys[1], WW, 8.4, f"Unique records U2\n{u2['unique_records_U2']:,}"); arrow(ax, R + WW / 2, ys[0], R + WW / 2, ys[1] + 8.4)
box(ax, R, ys[2], WW, 8.4, f"Rule-screen candidates\n{u2['rule_candidates']:,} (flags only)"); arrow(ax, R + WW / 2, ys[1], R + WW / 2, ys[2] + 8.4)
box(ax, R, ys[3] - 1.5, WW, 9.9, "Coverage audit only:\nnot screened by a person,\nnot synthesized", ls="--", fc=tint(ORANGE)); arrow(ax, R + WW / 2, ys[2], R + WW / 2, ys[3] + 8.4, ls="--")
box(ax, R, ys[4] - 3, WW, 8.4, "OpenAlex version-2 queries:\nrefused (quota); 0 pages", ls=":", ec=VERM, fs=5.9)
box(ax, R, ys[6], WW, 9.4, f"Targeted set T: {ev['studies_T']} known-item\nstudies (9 abstract-level,\n4 full text, 1 article)", fc=tint(PURPLE), fs=5.9)
box(ax, R, ys[7], WW, 8.4, "Reported separately;\nnever added to H77 counts", ls="--"); arrow(ax, R + WW / 2, ys[6], R + WW / 2, ys[7] + 8.4)
save(fig, "fig_flow")

# ---------------- Fig 3 corpus profile
prof = read(RES / "tables" / "corpus_profile.csv")
labels = {"Reasoning": "Reasoning", "Factuality/hallucination": "Factuality", "Evaluation": "Evaluation", "RAG/evidence grounding": "RAG / grounding",
          "Background/evolution": "Background", "Supporting/cross-cutting": "Supporting"}
order = ["Reasoning", "Factuality/hallucination", "Evaluation", "RAG/evidence grounding", "Background/evolution", "Supporting/cross-cutting"]
P = {r["theme"]: r for r in prof}
fig = plt.figure(figsize=(W, 3.9))
a = fig.add_axes([0.16, 0.66, 0.35, 0.29]); b = fig.add_axes([0.64, 0.66, 0.34, 0.29]); c = fig.add_axes([0.16, 0.13, 0.70, 0.34])
left = [0] * 6
for form, col, lab in (("Journal Article", BLUE, "Journal"), ("Conference Paper", GREEN, "Conference"), ("Preprint", ORANGE, "Preprint")):
    vals = [int(P[t][form]) for t in order]
    a.barh(range(6), vals, left=left, color=col, label=lab, height=0.7)
    for i, v in enumerate(vals):
        if v >= 3: a.text(left[i] + v / 2, i, str(v), ha="center", va="center", fontsize=5.5, color="white" if col == BLUE else "black")
    left = [l + v for l, v in zip(left, vals)]
a.set_yticks(range(6)); a.set_yticklabels([labels[t] for t in order]); a.invert_yaxis(); a.set_xlabel("Studies (n)")
a.legend(frameon=False, fontsize=5.5, loc="lower right", handlelength=1)
yr = n["year"]; keys = sorted(yr)
b.bar(range(len(keys)), [yr[k] for k in keys], color=SKY, width=0.7)
for i, k in enumerate(keys): b.text(i, yr[k] + 0.5, str(yr[k]), ha="center", fontsize=5.5)
b.set_xticks(range(len(keys))); b.set_xticklabels(keys, rotation=45, fontsize=5.5); b.set_ylabel("Studies (n)")
terms = [("interval", "Interval"), ("dispersion", "Dispersion"), ("significance_test", "Test"), ("repeats_or_seeds", "Repeats"),
         ("human_labels", "Human\nlabels"), ("agreement_stat", "Agreement\nstatistic"), ("calibration", "Calibration"),
         ("cost_or_latency", "Cost or\nlatency"), ("code_link", "Code/data\nlink"), ("limitations", "Limitations")]
th = [t for t in order if t in lex["by_theme"]]
M = [[100 * lex["by_theme"][t][k] / lex["by_theme"][t]["n"] for k, _ in terms] for t in th]
cmap = LinearSegmentedColormap.from_list("b", ["#FFFFFF", BLUE])
im = c.imshow(M, cmap=cmap, vmin=0, vmax=100, aspect="auto")
for i, t in enumerate(th):
    for j, (k, _) in enumerate(terms):
        c.text(j, i, str(lex["by_theme"][t][k]), ha="center", va="center", fontsize=5.5, color="white" if M[i][j] > 55 else "black")
c.set_xticks(range(len(terms))); c.set_xticklabels([" ".join(l.split()) for _, l in terms], fontsize=5.5, rotation=35, ha="right", rotation_mode="anchor")
c.set_yticks(range(len(th))); c.set_yticklabels([f"{labels[t]} ({lex['by_theme'][t]['n']})" for t in th])
for sp in c.spines.values(): sp.set_visible(False)
c.tick_params(length=0)
cb = fig.colorbar(im, ax=c, fraction=0.03, pad=0.02); cb.set_label("% of theme full texts", fontsize=5.5); cb.ax.tick_params(labelsize=5.5); cb.outline.set_linewidth(0.4)
fig.text(0.005, 0.965, "a", fontsize=8, fontweight="bold"); fig.text(0.545, 0.965, "b", fontsize=8, fontweight="bold"); fig.text(0.005, 0.475, "c", fontsize=8, fontweight="bold")
save(fig, "fig_corpus")

# ---------------- Fig 4 multi-axis taxonomy
fig, ax = canvas(2.75)
axes_ = [("Object evaluated", BLUE, ["Final answer", "Reasoning artefact", "Atomic claim", "Retrieved set", "Citation", "Score / judge\n/ benchmark"]),
         ("Relation asserted", GREEN, ["Correct", "Supported by\nsupplied source", "Sufficient", "Dependent on\n(artefact, evidence)", "Calibrated", "Transfers to\nnew condition"]),
         ("Evidence design", ORANGE, ["Single endpoint\nmeasurement", "Reference\ncomparison", "Paired\nperturbation", "Intervention\nor ablation", "Repetition and\nresampling", "Human or\nexpert audit"]),
         ("Reference", PURPLE, ["Gold answer", "Knowledge\nsource", "Supplied\ncontext", "Human\njudgement", "Model\njudge", "None\n(consistency)"]),
         ("Protocol condition", SKY, ["Prompt and\nscoring rule", "Item sample", "Language and\ndomain", "Model and\nversion", "Retriever and\ncorpus snapshot", "Date of run"])]
cw = 23.4
for j, (head, col, vals) in enumerate(axes_):
    x = 1 + j * 25.4
    box(ax, x, 61, cw, 7.5, head, fc=tint(col, 0.55), bold=True, fs=6.2)
    for i, v in enumerate(vals):
        box(ax, x, 52 - i * 10, cw, 8.4, v, fc=tint(col), fs=5.7, ec=col)
save(fig, "fig_taxonomy")

# ---------------- Fig 5 RAG pipeline and evidence relations
fig, ax = canvas(2.25)
stages = [("Query", 1), ("Retriever and\ncorpus snapshot", 22), ("Retrieved set\n(order, length)", 47), ("Generator", 72), ("Output claims\nand citations", 97)]
wid = [17, 21, 21, 21, 29]
for (t, x), w in zip(stages, wid):
    box(ax, x, 38, w, 10, t, fc=tint(BLUE), fs=6.3)
for x1, x2 in ((18, 22), (43, 47), (68, 72), (93, 97)): arrow(ax, x1, 43, x2, 43)
rel = [(22, "Relevance\nis an item related\nto the query?", 32.5), (47, "Sufficiency\ndoes the set contain\nenough to answer?", 57.5),
       (72, "Utilization\ndoes the output\nchange with the set?", 82.5), (97, "Support / attribution\ndoes the cited passage\nentail the claim?", 111.5)]
cols = [SKY, GREEN, ORANGE, PURPLE]
wr = [21, 21, 21, 29]
for (x, t, cx), col, w in zip(rel, cols, wr):
    box(ax, x, 16, w, 13.5, t, fc=tint(col), ec=col, fs=5.7); arrow(ax, cx, 38, cx, 29.5, ls="--", color=GREY)
needs = [(22, "needs: relevance\nlabels", 21), (47, "needs: required-\nfact reference", 21), (72, "needs: paired\ncontext intervention", 21), (97, "needs: claim-level\nentailment labels", 29)]
for x, t, w in needs: box(ax, x, 3, w, 9, t, fs=5.6, ls=":")
for (x, _, cx), w in zip(rel, wr): arrow(ax, cx, 16, cx, 12, color=GREY)
ax.text(10.5, 22, "Evidence\nrelations\n(not a\nsequence)", ha="center", va="center", fontsize=6, fontweight="bold")
ax.text(10.5, 7.5, "Evidence\nneeded", ha="center", va="center", fontsize=6, fontweight="bold")
ax.text(63.5, 53, "Pipeline (data flow)", ha="center", fontsize=7, fontweight="bold")
save(fig, "fig_rag")

# ---------------- Fig 6 robustness
cl = [r for r in rob["claims"] if r["claim"] in ("C1", "C2", "C3", "C4")]
cols_ = [("direct_all", "All"), ("A4_direct_non_preprint", "No\npreprints"), ("A5_direct_full_text", "Full text\nonly"),
         ("A6_direct_no_comparison_concern", "No\ncontrol\nconcern"), ("A7_direct_H77_only", "H77\nonly"), ("A8_direct_min", "Ambiguous\nas weak"), ("A8_direct_max", "Ambiguous\nas strong")]
M = [[r[k] for k, _ in cols_] for r in cl]
fig = plt.figure(figsize=(W, 3.5))
a = fig.add_axes([0.20, 0.62, 0.76, 0.27])
cmap = LinearSegmentedColormap.from_list("g", ["#FFFFFF", GREEN])
a.imshow(M, cmap=cmap, vmin=0, vmax=max(map(max, M)), aspect="auto")
for i in range(len(M)):
    for j in range(len(cols_)):
        a.text(j, i, str(M[i][j]), ha="center", va="center", fontsize=6.5, color="white" if M[i][j] >= 5 else "black", fontweight="bold" if M[i][j] < 2 else "normal")
        if M[i][j] < 2: a.add_patch(plt.Rectangle((j - 0.48, i - 0.46), 0.96, 0.92, fill=False, ec=VERM, lw=1.0))
a.set_xticks(range(len(cols_))); a.set_xticklabels([l for _, l in cols_], fontsize=5.6); a.xaxis.tick_top()
a.set_yticks(range(4)); a.set_yticklabels(["C1 outcome ≠ faithful", "C2 correct ≠ supported", "C3 relevant ≠ used", "C4 score ≠ valid"])
a.tick_params(length=0)
for sp in a.spines.values(): sp.set_visible(False)
b = fig.add_axes([0.20, 0.10, 0.33, 0.36])
A = read(RES / "A1_score_drop_one.csv")
names = {"Theme Relevance": "Theme relevance", "Technical Depth": "Technical depth", "Venue/Citation Influence": "Venue / citation", "Recency": "Recency", "Research Gap Contribution": "Research gap"}
y = range(len(A))
b.barh([i - 0.2 for i in y], [int(r["core_lost"]) for r in A], height=0.38, color=VERM, label="High-priority lost")
b.barh([i + 0.2 for i in y], [int(r["newly_retained"]) for r in A], height=0.38, color=SKY, label="Newly retained")
b.set_yticks(list(y)); b.set_yticklabels([names[r["dropped_dimension"]] for r in A]); b.invert_yaxis(); b.set_xlabel(f"Records (cut applied to {rob['A1']['pool']:,})")
b.legend(frameon=False, fontsize=5.5, loc="lower right", handlelength=1)
d = fig.add_axes([0.70, 0.10, 0.27, 0.36])
a3 = rob["A3"]
vals = [("Historical raw", a3["in_historical_raw"]), ("Screened pool", a3["in_historical_screened_pool"]), ("H77", a3["in_H77"]), ("Version-2 arXiv", a3["in_U2"]), ("Raw or arXiv", a3["in_any"])]
d.barh(range(5), [v for _, v in vals], color=BLUE, height=0.65)
for i, (_, v) in enumerate(vals): d.text(v + 0.2, i, str(v), va="center", fontsize=5.8)
d.set_yticks(range(5)); d.set_yticklabels([k for k, _ in vals]); d.invert_yaxis(); d.set_xlim(0, a3["total"]); d.set_xticks([0, 7, 14]); d.set_xlabel(f"Known items found (of {a3['total']})")
fig.text(0.005, 0.955, "a", fontsize=8, fontweight="bold"); fig.text(0.005, 0.485, "b", fontsize=8, fontweight="bold"); fig.text(0.545, 0.485, "c", fontsize=8, fontweight="bold")
save(fig, "fig_robust")
print("figures written")
