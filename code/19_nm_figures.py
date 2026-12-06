#!/usr/bin/env python3
"""Figures for the two-column journal-style version (01_Paper_NM/figure), 180 mm wide.

Re-draws the figures of 08_figures.py and 10_coverage.py at journal width with the Wong colour-blind-safe palette,
and adds fig_results and fig_shift, which plot extracted values from 03_Evidence/data/results_values.csv. No number is typed by hand.
Run after 08_figures.py and 10_coverage.py.
"""
import csv, json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, RES = ROOT / "03_Evidence" / "data", ROOT / "04_Outputs" / "results"
FIG, OUT = ROOT / "01_Paper_NM" / "figure", RES / "figures_nm"
FIG.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
MM = 1 / 25.4
W = 180 * MM
K, MG, WH = "#000000", "#989C9F", "#ffffff"
BLUE, ORANGE, SKY, GREEN, VERM, PURPLE = "#4072AD", "#E87B42", "#99BADF", "#52936F", "#BA4A50", "#7977AE"
DGREY = "#3C3E40"
BLUES = ["#FFFFFF", "#C2D9EA", "#7FA8D3", "#4072AD", "#093A6B"]
GREENS = ["#FFFFFF", "#CCE6D4", "#7EB79B", "#337151"]


def read(p):
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def restyled_originals():
    """Execute 08_figures.py with output folder, width, palette and box style replaced."""
    src = (ROOT / "02_Code" / "08_figures.py").read_text(encoding="utf-8")

    def sub(a, b, count=1):
        nonlocal src
        assert src.count(a) >= 1, a
        src = src.replace(a, b) if count == 0 else src.replace(a, b, count)

    sub('ROOT / "01_Paper" / "figure"', 'ROOT / "01_Paper_NM" / "figure"')
    sub('OUT2 = RES / "figures"', 'OUT2 = RES / "figures_nm"')
    sub("W = 5.0", f"W = {W:.4f}")
    for a, b in (('"Sections 4–7"', '"Results"'), ('"Sections 4–7, 9"', '"Results"'), ('"Section 8"', '"Results"'),
                 ('"Sections 10–12"', '"Results and\\nDiscussion"')):
        sub(a, b, 0)
    sub('a.set_xlabel("Studies (n)")', 'a.set_xlabel("Studies (n)"); a.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))')
    stages = ('ax.set_xlim(-6, 127)\n'
              'for lab, lo, hi in (("Identification", ys[1], ys[0] + 8.4), ("Screening", ys[4], ys[2] + 8.4), ("Included", ys[7], ys[5] + 8.4)):\n'
              '    ax.add_patch(plt.Rectangle((-5.5, lo), 5, hi - lo, fc="#C2D9EA", ec="#4072AD", lw=0.5))\n'
              '    ax.text(-3, (lo + hi) / 2, lab, rotation=90, ha="center", va="center", fontsize=6.5, fontweight="bold")\n')
    sub('save(fig, "fig_flow")', stages + 'save(fig, "fig_flow")')
    sub('BLACK, ORANGE, SKY, GREEN, YELLOW, BLUE, VERM, PURPLE = "#000000", "#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"',
        f'BLACK, ORANGE, SKY, GREEN, YELLOW, BLUE, VERM, PURPLE = "#000000", "{ORANGE}", "{SKY}", "{GREEN}", "#F4B84B", "{BLUE}", "{VERM}", "{PURPLE}"')
    sub('GREY = "#999999"', f'GREY = "{MG}"')
    sub('LinearSegmentedColormap.from_list("b", ["#FFFFFF", BLUE])', f'LinearSegmentedColormap.from_list("b", {BLUES})')
    sub('LinearSegmentedColormap.from_list("g", ["#FFFFFF", GREEN])', f'LinearSegmentedColormap.from_list("g", {GREENS})')
    exec(compile(src, "08_figures_nm", "exec"), {"__file__": str(ROOT / "02_Code" / "08_figures.py"), "__name__": "nm"})


def style():
    matplotlib.rcParams.update({"font.family": "Arial", "font.size": 6.5, "pdf.fonttype": 42, "ps.fonttype": 42,
                                "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
                                "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                                "legend.fontsize": 5.8, "xtick.labelsize": 6, "ytick.labelsize": 6, "axes.grid": False})


def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", pad_inches=0.02, dpi=220)
    plt.close(fig)


def coverage():
    rel = read(DATA / "study_relations.csv")
    keys = [("outcome", "Outcome correctness"), ("artifact", "Artifact correctness"), ("trace", "Trace dependence"),
            ("factual", "Factual correctness"), ("support", "Source support"), ("relevance", "Relevance"),
            ("sufficiency", "Sufficiency"), ("evidence", "Evidence dependence"),
            ("calibration", "Calibration or uncertainty"), ("protocol", "Protocol or evaluator sensitivity")]
    doms = ["Reasoning", "Factuality and hallucination", "Evaluation", "RAG and evidence grounding"]
    n = lambda d, k=None, s=None: len({r["study_id"] for r in rel if r["domain"] == d and (k is None or r["relation"] == k)
                                       and (s is None or r["set"] == s)})
    M = [[n(d, k) / max(1, n(d)) for k, _ in keys] for d in doms]
    style()
    fig, ax = plt.subplots(figsize=(W * 0.78, 2.35))
    ax.imshow(M, cmap=LinearSegmentedColormap.from_list("k", BLUES), vmin=0, vmax=1, aspect="auto")
    for i, d in enumerate(doms):
        for j, (k, _) in enumerate(keys):
            h, t = n(d, k, "H77"), n(d, k, "T")
            ax.text(j, i, "0" if not h + t else (f"{h}+{t}" if t else f"{h}"), ha="center", va="center", fontsize=6.2,
                    color=WH if M[i][j] > 0.5 else K)
    ax.set_xticks(range(len(keys)), [l for _, l in keys], rotation=40, ha="right", rotation_mode="anchor")
    ax.set_yticks(range(len(doms)), [f"{d} ({n(d, s='H77')}+{n(d, s='T')})" for d in doms])
    for s in ax.spines.values():
        s.set_visible(True)
    ax.tick_params(length=0)
    save(fig, "fig_coverage")


def results():
    V = read(DATA / "results_values.csv")

    def val(rid, **kw):
        hit = [r for r in V if r["result_id"] == rid and all(r[k] == v for k, v in kw.items())]
        assert len(hit) == 1, (rid, kw, len(hit))
        return float(hit[0]["value"])

    def models(rid):
        return list(dict.fromkeys(r["model"] for r in V if r["result_id"] == rid))

    style()
    fig = plt.figure(figsize=(W, 150 * MM))
    gs = fig.add_gridspec(3, 2, hspace=0.95, wspace=0.55, left=0.14, right=0.98, top=0.95, bottom=0.07)
    lab = lambda ax, s, x=-0.30: ax.text(x, 1.12, s, transform=ax.transAxes, fontsize=8, fontweight="bold", va="top")
    ttl = lambda ax, s: ax.set_title(s, fontsize=6.5, loc="left", pad=4)

    def dumbbell(ax, names, lo, hi, l1, l2, xlab, xmax=100, hc=BLUE):
        for i, (a, b) in enumerate(zip(lo, hi)):
            ax.plot([a, b], [i, i], color=MG, lw=0.8, zorder=1)
        y = range(len(names))
        ax.scatter(lo, y, s=17, marker="o", fc=WH, ec=hc, lw=0.9, zorder=2, label=l1)
        ax.scatter(hi, y, s=17, marker="o", fc=hc, ec=hc, lw=0.9, zorder=2, label=l2)
        ax.set_yticks(list(y), names); ax.set_ylim(len(names) - 0.4, -0.6); ax.set_xlim(0, xmax); ax.set_xlabel(xlab)

    # a: one set of outputs, two scorers
    ax = fig.add_subplot(gs[0, 0]); m = models("R06")
    dumbbell(ax, m, [val("R06", dataset="RGB-zh", model=x, condition="exact_match") for x in m],
             [val("R06", dataset="RGB-zh", model=x, condition="chatgpt_judge") for x in m],
             "Exact match", "Model judge", "Rejection rate (%)", 60, VERM)
    ttl(ax, "Same responses, two scorers (RGB-zh)"); ax.legend(loc="lower right", handletextpad=0.2); lab(ax, "a")

    # b: same models and items, four scoring rules
    ax = fig.add_subplot(gs[0, 1])
    rules = [("OpenCompass_letter", "Letter probability", "o", DGREY), ("raw", "Raw", "s", BLUE), ("token_normalised", "Token-normalised", "^", ORANGE),
             ("byte_normalised", "Byte-normalised", "D", GREEN)]
    ds = ["HellaSwag", "MedQA", "MMLU", "OpenBookQA"]
    for j, (c, name, mk, fc) in enumerate(rules):
        ax.scatter([val("R17", model="Mistral-7B", dataset=d, condition=c) for d in ds], [i + (j - 1.5) * 0.16 for i in range(4)],
                   s=17, marker=mk, fc=fc, ec=fc, lw=0.6, label=name)
    ax.set_yticks(range(4), ds); ax.set_ylim(3.6, -0.6); ax.set_xlim(0, 100); ax.set_xlabel("Accuracy (%)")
    ttl(ax, "Same items, four scoring rules (Mistral-7B)")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), handletextpad=0.1, fontsize=5.4)
    pos = ax.get_position(); ax.set_position([pos.x0, pos.y0, pos.width * 0.70, pos.height]); lab(ax, "b", -0.28)

    # c: answer extraction
    ax = fig.add_subplot(gs[1, 0])
    cond = [("8_shot", "Eight-shot", SKY), ("zero_shot", "Zero-shot", ORANGE), ("zero_shot_fixed_extraction", "Zero-shot,\nfixed extraction", BLUE)]
    for i, (c, name, fc) in enumerate(cond):
        v = val("R18", condition=c)
        ax.barh(i, v, color=fc, ec=K, lw=0.5, height=0.65); ax.text(v + 1, i, f"{v:.2f}", va="center", fontsize=5.8)
    ax.set_yticks(range(3), [n for _, n, _ in cond]); ax.invert_yaxis(); ax.set_xlim(0, 112); ax.set_xticks(range(0, 101, 25))
    ax.set_xlabel("GSM8K accuracy (%)"); ttl(ax, "Answer extraction (Qwen2.5-72B-Instruct)"); lab(ax, "c")

    # d: intrinsic self-correction
    ax = fig.add_subplot(gs[1, 1])
    mk = {"GSM8K": ("o", BLUE), "CommonSenseQA": ("s", ORANGE), "HotpotQA": ("^", GREEN)}
    for d, (s, col) in mk.items():
        for model, ls, fc in (("GPT-3.5", "--", WH), ("GPT-4", "-", col)):
            ax.plot([1, 3, 5], [val("R01", dataset=d, model=model, condition=f"{c}_call{'s' if c > 1 else ''}") for c in (1, 3, 5)],
                    marker=s, ms=3.8, mfc=fc, mec=col, color=col, ls=ls, lw=0.9, label=f"{d}, {model}")
    ax.set_xticks([1, 3, 5]); ax.set_xlim(0.7, 5.3); ax.set_ylim(0, 100); ax.set_xlabel("Model calls (n)"); ax.set_ylabel("Accuracy (%)")
    ttl(ax, "Intrinsic self-correction"); ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), handlelength=2.2, fontsize=5.4)
    pos = ax.get_position(); ax.set_position([pos.x0 - 0.02, pos.y0, pos.width * 0.62, pos.height]); lab(ax, "d", -0.26)

    # e: closed book versus oracle passage
    ax = fig.add_subplot(gs[2, 0]); m = models("R04")
    dumbbell(ax, m, [val("R04", model=x, condition="closed_book") for x in m], [val("R04", model=x, condition="oracle") for x in m],
             "Closed book", "Oracle passage", "NaturalQuestions-Open accuracy (%)", hc=BLUE)
    ttl(ax, "Supplying the answer-bearing passage"); ax.legend(loc="upper left", handletextpad=0.2); lab(ax, "e")

    # f: factual precision versus citation precision
    ax = fig.add_subplot(gs[2, 1])
    m = [x for x in models("R22") if any(r["result_id"] == "R22" and r["model"] == x and r["metric"] == "factscore_pct" for r in V)]
    h = 0.38
    ax.barh([i - h / 2 for i in range(len(m))], [val("R22", model=x, metric="factscore_pct") for x in m], height=h, color=SKY,
            label="Factual precision (biographies)")
    ax.barh([i + h / 2 for i in range(len(m))], [val("R22", model=x, metric="citation_precision_pct") for x in m], height=h, color=VERM,
            label="Citation precision (ASQA)")
    ax.set_yticks(range(len(m)), m); ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel("Score (%)")
    ax.set_ylim(len(m) + 0.7, -0.6); ax.legend(loc="lower right", handlelength=1.2, borderaxespad=0.1)
    ttl(ax, "Two relations, two tasks"); lab(ax, "f")
    save(fig, "fig_results")


def shifts():
    """Signed differences within one comparison, separated by what was changed. Nothing is pooled."""
    V = read(DATA / "results_values.csv")
    rows = []

    def pairs(group, kind, rid, a, b, keys=("dataset", "model"), metric=None):
        sel = [r for r in V if r["result_id"] == rid and (metric is None or r["metric"] == metric)]
        base = {tuple(r[k] for k in keys): float(r["value"]) for r in sel if r["condition"] == a}
        for r in sel:
            k = tuple(r[x] for x in keys)
            if r["condition"] == b and k in base:
                rows.append({"group": group, "changed": kind, "result_id": rid, "dataset": r["dataset"], "model": r["model"],
                             "from": a, "to": b, "from_value": base[k], "to_value": float(r["value"]),
                             "difference_points": round(float(r["value"]) - base[k], 2)})

    pairs("Scorer: exact match to model judge", "measurement", "R06", "exact_match", "chatgpt_judge")
    for alt in ("raw", "token_normalised", "byte_normalised"):
        pairs("Multiple-choice scoring rule", "measurement", "R17", "OpenCompass_letter", alt)
    pairs("Answer-extraction rule", "measurement", "R18", "zero_shot", "zero_shot_fixed_extraction")
    pairs("Prompt: standard to chain-of-thought", "system", "R16", "standard", "chain_of_thought")
    pairs("Intrinsic self-correction: 1 to 5 calls", "system", "R01", "1_call", "5_calls")
    pairs("Input: closed book to oracle passage", "system", "R04", "closed_book", "oracle")
    with open(RES / "measurement_shifts.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    groups = list(dict.fromkeys(r["group"] for r in rows))
    summary = {}
    for g in groups:
        d = [r["difference_points"] for r in rows if r["group"] == g]
        summary[g] = {"n": len(d), "min": min(d), "max": max(d), "changed": next(r["changed"] for r in rows if r["group"] == g)}
    for kind in ("measurement", "system"):
        d = [abs(r["difference_points"]) for r in rows if r["changed"] == kind]
        summary[kind] = {"n": len(d), "max_abs": max(d), "min_abs": min(d)}
    (RES / "measurement_shifts.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    style()
    fig, ax = plt.subplots(figsize=(W * 0.80, 2.7))
    pos, y = {}, 0.0
    for i, g in enumerate(groups):
        if i and summary[g]["changed"] != summary[groups[i - 1]]["changed"]:
            y += 0.7
        pos[g] = y; y += 1
    for g in groups:
        d = sorted(r["difference_points"] for r in rows if r["group"] == g)
        col, mk = (VERM, "o") if summary[g]["changed"] == "measurement" else (BLUE, "s")
        ax.plot([d[0], d[-1]], [pos[g]] * 2, color=col, lw=0.8, alpha=0.45)
        ax.scatter(d, [pos[g] + ((k % 3) - 1) * 0.12 if len(d) > 1 else pos[g] for k in range(len(d))], s=16, marker=mk,
                   fc=col, ec=WH, lw=0.4, zorder=3)
    ax.axvline(0, color=K, lw=0.5, ls=":")
    ax.set_yticks([pos[g] for g in groups], [f"{g} ({summary[g]['n']})" for g in groups]); ax.set_ylim(y - 0.4, -0.6)
    ax.set_xlabel("Difference within one comparison (percentage points)")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color=VERM, ms=4, label="Only the measurement changed"),
                       Line2D([], [], marker="s", ls="", color=BLUE, ms=4, label="Prompt, calls or input changed")],
              loc="lower center", bbox_to_anchor=(0.35, 1.0), ncol=2, handletextpad=0.2)
    save(fig, "fig_shift")


restyled_originals()
coverage()
results()
shifts()
print("journal-style figures written to", FIG)
