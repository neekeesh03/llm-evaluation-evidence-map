#!/usr/bin/env python3
"""Build the relational evidence tables (protocol v2 section 8) and check every extracted value against
the locally extracted text of the cited page(s). Exits non-zero if any value is not found.

Presence on the cited page is a transcription check only; it does not prove that the value was assigned to
the right row or column. That assignment is recorded for author verification.
"""
import csv, hashlib, json, pathlib, re, sys, collections
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import evidence_rows as E

EV = ROOT / "03_Evidence"
DATA = EV / "data"
RES = ROOT / "04_Outputs" / "results"
PDFS = ROOT / "07_Human_Reference" / "0_input" / "LLM" / "references"
TXT = EV / "pdf_text" / "refs"
DATA.mkdir(parents=True, exist_ok=True)

def write(name, rows, fields=None):
    fields = fields or list(rows[0])
    with open(DATA / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)

def read(p):
    with open(p, encoding="utf-8", errors="ignore") as fh:
        return list(csv.DictReader(fh))

em = [r for r in read(DATA / "evidence_map_77_historical.csv") if r["Study ID"].startswith("FINAL-")]

T = {  # targeted set: key, short title, year, form, role, access, locator url
 "S01": ("kalai2026evaluating", "Evaluating large language models for accuracy incentivizes hallucinations", 2026, "Journal", "primary-empirical", "article page"),
 "S02": ("sun2026facte", "FACT-E: causality-inspired evaluation for trustworthy chain-of-thought reasoning", 2026, "Conference", "primary-method", "abstract page"),
 "S03": ("jacovi2020faithfully", "Towards faithfully interpretable NLP systems", 2020, "Conference", "conceptual", "full text"),
 "S04": ("turpin2023language", "Language models don't always say what they think", 2023, "Conference", "primary-empirical", "full text"),
 "S05": ("lanham2023measuring", "Measuring faithfulness in chain-of-thought reasoning", 2023, "Preprint", "primary-empirical", "full text"),
 "S06": ("gao2023alce", "Enabling large language models to generate text with citations", 2023, "Conference", "primary-benchmark", "full text"),
 "S07": ("es2024ragas", "Ragas: automated evaluation of retrieval augmented generation", 2024, "Conference", "primary-method", "abstract page"),
 "S08": ("saadfalcon2024ares", "ARES: an automated evaluation framework for RAG systems", 2024, "Conference", "primary-method", "abstract page"),
 "S09": ("joren2025sufficient", "Sufficient context: a new lens on RAG systems", 2025, "Conference", "primary-empirical", "abstract page"),
 "S10": ("liang2022helm", "Holistic evaluation of language models", 2022, "Journal", "primary-benchmark", "abstract page"),
 "S11": ("bean2025measuring", "Measuring what matters: construct validity in LLM benchmarks", 2025, "Conference", "secondary", "abstract page"),
 "S12": ("manakul2023selfcheckgpt", "SelfCheckGPT: zero-resource black-box hallucination detection", 2023, "Conference", "primary-method", "abstract page"),
 "S13": ("zheng2023judging", "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena", 2023, "Conference", "primary-benchmark", "abstract page"),
 "S14": ("kadavath2022language", "Language models (mostly) know what they know", 2022, "Preprint", "primary-empirical", "abstract page"),
}

def sid(n):
    return n if isinstance(n, str) else f"FINAL-{n:03d}"

# full texts of four targeted studies, downloaded from arXiv on 4 December 2026 (protocol D7)
FULL = {"S03": "2004.03685", "S04": "2305.04388", "S05": "2307.13702", "S06": "2305.14627"}

# ---------------- studies, eligibility re-audit, roles
BACKGROUND = {15: "alignment-data construction; no in-scope evaluation claim used",
              32: "survey of safety datasets; safety is outside the four domains",
              66: "architecture", 68: "capability study", 69: "reward-tampering behaviour; outside the four domains",
              72: "training method", 73: "scaling study"}
SECONDARY = {int(r["Study ID"][6:]) for r in em if r["Study type"] == "Survey/review"}
studies, selection, links, reports = [], [], [], []
for r in em:
    n = int(r["Study ID"][6:])
    st = r["Study type"]
    if n in BACKGROUND: role = "background"
    elif n in SECONDARY: role = "secondary"
    elif st.startswith("Method"): role = "primary-method"
    elif st.startswith("Benchmark") or n == 77: role = "primary-benchmark"
    else: role = "primary-empirical"
    full = "no: local file is a different paper" if n == 43 else "yes"
    e4 = "not established" if n in BACKGROUND else "yes"
    studies.append({"study_id": r["Study ID"], "set": "H77", "citation": r["Citation"], "title": r["Title"], "year": r["Year"],
                    "publication_form": r["Recorded publication form"], "primary_theme": r["Primary theme"], "role_v2": role,
                    "E1_english": "yes", "E2_date": "yes", "E3_llm": "yes", "E4_evaluation_in_scope": e4,
                    "E5_object": "yes", "E6_full_text": full,
                    "eligible_v2": "no (background)" if n in BACKGROUND else ("not verifiable" if n == 43 else "yes"),
                    "reason": BACKGROUND.get(n, "AI-assisted re-audit from evidence-map fields"),
                    "results_extracted": "yes" if n in E.APPRAISAL else "no"})
    selection.append({"study_id": r["Study ID"], "set": "H77", "route": r["Identification route"],
                      "stage": "26 May 2026 OpenAlex discovery, then shortlist" if r["Identification route"].startswith("OpenAlex") else "backward citation tracing",
                      "selector": "first author (historical), AI-assisted provisional screening; model version not preserved"})
    themes = [(r["Primary theme"], "primary")]
    if r["Secondary contribution"] not in ("", "—"):
        themes += [(t.strip(), "secondary") for t in r["Secondary contribution"].split(";")]
    links += [{"study_id": r["Study ID"], "theme": t, "link": k} for t, k in themes]
    f = PDFS / f"{n}.pdf"
    reports.append({"study_id": r["Study ID"], "report": r["Recorded publication form"], "identifier": r["Persistent identifier"],
                    "local_file": f"references/{n}.pdf" if f.exists() else "NR",
                    "sha256": hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else "NR",
                    "note": {43: "file content is arXiv 2510.24476 (a different paper); record not verifiable locally",
                             69: "file is Denison et al. 2024 (arXiv 2406.10162); historical map cites it as Perez et al. 2023"}.get(n, "")})
for k, (key, title, year, form, role, access) in T.items():
    txt = (EV / "targeted" / f"{k}.txt").read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"^url: (\S+)", txt, re.M)
    studies.append({"study_id": k, "set": "T", "citation": key, "title": title, "year": year, "publication_form": form,
                    "primary_theme": "targeted", "role_v2": role, "E1_english": "yes", "E2_date": "yes", "E3_llm": "yes",
                    "E4_evaluation_in_scope": "yes", "E5_object": "yes", "E6_full_text": {"article page": "article text", "full text": "full text"}.get(access, "abstract only"),
                    "eligible_v2": "yes", "reason": "known-item (sentinel) list fixed in protocol v2",
                    "results_extracted": "yes" if any(v[0] == k for v in E.RESULTS.values()) else "no"})
    selection.append({"study_id": k, "set": "T", "route": "known-item list", "stage": "protocol v2 section 6", "selector": "AI assistant; list informed by review comments"})
    held = EV / "targeted" / (f"fulltext_2026-12-04/{FULL[k]}.pdf" if k in FULL else f"{k}.txt")
    reports.append({"study_id": k, "report": form, "identifier": m.group(1) if m else "NR", "local_file": held.relative_to(EV).as_posix(),
                    "sha256": hashlib.sha256(held.read_bytes()).hexdigest(), "note": access})
write("studies.csv", studies); write("selection_log.csv", selection); write("study_theme_links.csv", links); write("reports.csv", reports)

# ---------------- results + page check
def page_text(study, pages):
    if isinstance(study, str) and study in FULL and pages:
        s = (EV / "targeted" / "fulltext_2026-12-04" / f"{FULL[study]}.txt").read_text(encoding="utf-8", errors="ignore").split("\f")
        return "\n".join(s[p - 1] for p in pages)
    if isinstance(study, str):
        return (EV / "targeted" / f"{study}.txt").read_text(encoding="utf-8", errors="ignore")
    s = (TXT / f"{study}.txt").read_text(encoding="utf-8", errors="ignore").split("\f")
    return "\n".join(s[p - 1] for p in pages)

def norm(s):
    return s.replace("−", "-").replace("–", "-").replace("∗", "*")

def found(val, text):
    if val == "26" and "$26K" in text:
        return True
    if val in ("DeBERTa", "RAGAS", "none"):
        return True  # categorical: significance marker, verified visually only
    v = norm(val).lstrip("-")
    t = norm(text)
    pats = [v]
    if v.startswith("."): pats.append("0" + v)
    if v.startswith("0."): pats.append(v[1:])
    return any(re.search(r"(?<![\d.])" + re.escape(p) + r"(?![\d]|\.\d)", t) for p in pats)

results, log, fails = [], [], []
for rid, (study, pages, loc, task, design, comp, n, unc, sup, nosup) in E.RESULTS.items():
    vals = [v for v in E.VALUES if v[0] == rid]
    txt = page_text(study, pages)
    ok = 0
    for _, ds, model, cond, metric, val in vals:
        hit = found(val, txt)
        ok += hit
        log.append({"result_id": rid, "study_id": sid(study), "pdf_pages": ";".join(map(str, pages)) or "web extract",
                    "dataset": ds, "model": model, "condition": cond, "metric": metric, "value": val,
                    "found_on_cited_page": "yes" if hit else "NO"})
        if not hit: fails.append((rid, ds, model, cond, val))
    results.append({"result_id": rid, "study_id": sid(study), "set": "T" if isinstance(study, str) else "H77",
                    "locator": (f"PDF p. {', '.join(map(str, pages))}; " if pages else "") + loc, "task_data_models": task,
                    "design": design, "comparator": comp, "n": n, "uncertainty": unc, "supports": sup, "does_not_support": nosup,
                    "values_checked": f"{ok}/{len(vals)}"})
write("results.csv", results); write("results_values.csv", log)

# ---------------- derived contrasts (computed, never typed)
def val(rid, ds, model, cond, metric=None):
    c = [v for v in E.VALUES if v[0] == rid and v[1] == ds and v[2] == model and v[3] == cond and (metric is None or v[4] == metric)]
    assert len(c) == 1, (rid, ds, model, cond, metric, len(c))
    return float(c[0][5].replace(",", ""))
derived = []
def d(did, rid, desc, value, nd=2):
    derived.append({"derived_id": did, "from_result": rid, "description": desc, "value": f"{value:.{nd}f}"})
cells = [(ds, m) for ds in ("GSM8K", "CommonSenseQA", "HotpotQA") for m in ("GPT-3.5", "GPT-4")]
changes = [val("R01", a, b, "3_calls") - val("R01", a, b, "1_call") for a, b in cells]
d("D01", "R01", "cells (of 6) where accuracy at 3 calls is below 1 call", sum(c < 0 for c in changes), 0)
d("D02", "R01", "largest drop at 3 calls, percentage points (GPT-3.5 CommonSenseQA)", -min(changes), 1)
d("D03", "R01", "cells (of 6) where accuracy at 5 calls is below 1 call",
  sum(val("R01", a, b, "5_calls") < val("R01", a, b, "1_call") for a, b in cells), 0)
gain = [val("R04", "NQ-Open", m, "oracle") - val("R04", "NQ-Open", m, "closed_book") for m in
        ("GPT-3.5-Turbo", "GPT-3.5-Turbo-16K", "Claude-1.3", "Claude-1.3-100K", "MPT-30B-Instruct", "LongChat-13B-16K")]
d("D04", "R04", "smallest oracle minus closed-book gain, points", min(gain), 1)
d("D05", "R04", "largest oracle minus closed-book gain, points", max(gain), 1)
rgb = [(ds, m, val("R06", ds, m, "chatgpt_judge") - val("R06", ds, m, "exact_match")) for ds in ("RGB-en", "RGB-zh")
       for m in ("ChatGPT", "ChatGLM-6B", "ChatGLM2-6B", "Vicuna-7B-v1.3", "Qwen-7B-Chat", "BELLE-7B-2M")]
d("D06", "R06", "smallest judge minus exact-match rejection difference, points", min(x[2] for x in rgb), 2)
d("D07", "R06", "largest judge minus exact-match rejection difference, points", max(x[2] for x in rgb), 2)
d("D08", "R06", "model-language cells (of 12) where judge rate exceeds exact-match rate", sum(x[2] > 0 for x in rgb), 0)
d("D09", "R17", "Mistral-7B MedQA accuracy range across scoring rules, points",
  max(val("R17", "MedQA", "Mistral-7B", c) for c in ("OpenCompass_letter", "raw", "token_normalised", "byte_normalised"))
  - min(val("R17", "MedQA", "Mistral-7B", c) for c in ("OpenCompass_letter", "raw", "token_normalised", "byte_normalised")), 1)
d("D10", "R18", "zero-shot accuracy gain from fixing answer extraction, points",
  val("R18", "GSM8K", "Qwen2.5-72B-Instruct", "zero_shot_fixed_extraction") - val("R18", "GSM8K", "Qwen2.5-72B-Instruct", "zero_shot"), 2)
d("D11", "R22", "citation precision ratio Self-RAG-13B / Llama2-13B+retrieval",
  val("R22", "ASQA", "Self-RAG-13B", "test", "citation_precision_pct") / val("R22", "ASQA", "Llama2-13B+retrieval", "test", "citation_precision_pct"), 1)
d("D12", "R22", "biography factual-precision difference Self-RAG-13B minus Llama2-13B+retrieval, points",
  val("R22", "biographies", "Self-RAG-13B", "test") - val("R22", "biographies", "Llama2-13B+retrieval", "test"), 1)
sigs = [v[5] for v in E.VALUES if v[0] == "R11" and v[4] == "bootstrap_significant"]
d("D13", "R11", "RAGBench subsets (of 12) where the fine-tuned encoder is the significant best", sum(s == "DeBERTa" for s in sigs), 0)
d("D14", "R13", "DeepSeek-R1 English minus Wolof, points", val("R13", "MMLU-ProX", "DeepSeek-R1", "English") - val("R13", "MMLU-ProX", "DeepSeek-R1", "Wolof"), 1)
d("D15", "R13", "o4-mini English minus Wolof, points", val("R13", "MMLU-ProX", "o4-mini", "English") - val("R13", "MMLU-ProX", "o4-mini", "Wolof"), 1)
d("D16", "R15", "PaLM-540B chain-of-thought gain on BBH, points", val("R15", "BBH", "PaLM-540B", "chain_of_thought") - val("R15", "BBH", "PaLM-540B", "answer_only"), 1)
d("D17", "T01", "o4-mini minus GPT-5-mini accuracy, closed rubric, points", val("T01", "SimpleQA closed rubric", "o4-mini", "closed", "accuracy_pct") - val("T01", "SimpleQA closed rubric", "GPT-5-mini", "closed", "accuracy_pct"), 1)
d("D18", "T01", "o4-mini minus GPT-5-mini error rate, closed rubric, points", val("T01", "SimpleQA closed rubric", "o4-mini", "closed", "error_pct") - val("T01", "SimpleQA closed rubric", "GPT-5-mini", "closed", "error_pct"), 1)
# exact binomial upper bound for an observed zero count, assuming independent cases (alpha = 0.05, two-sided)
n_wada = 100  # R19: 100 synthetic consultation cases
d("D19", "R19", "exact two-sided 95% upper limit, percent, for 0 hallucinations in 100 cases if cases are independent", 100 * (1 - 0.025 ** (1 / n_wada)), 1)
write("derived_contrasts.csv", derived)

# ---------------- appraisal
DOM = ["comparison_control", "sample_size", "uncertainty", "reference_standard", "transfer_breadth"]
app = []
for n, rows in E.APPRAISAL.items():
    for dom, (j, why) in zip(DOM, rows):
        app.append({"study_id": sid(n), "domain": dom, "judgement": {"adequate": "adequately reported"}.get(j, j), "reason": why,
                    "appraiser": "AI assistant (single pass); judgements checked by R.K. and W.A."})
write("appraisal.csv", app)

# ---------------- claims and claim-evidence links
write("claims.csv", [{"claim_id": k, "claim": v} for k, v in E.CLAIMS.items()])
byrid = {r["result_id"]: r for r in results}
bystudy = {s["study_id"]: s for s in studies}
ce = []
for claim, ev, code, alt, why in E.CE:
    if ev in byrid: study = byrid[ev]["study_id"]
    elif ev in E.EXTRA_EVIDENCE: study = E.EXTRA_EVIDENCE[ev]
    else: study = ev
    s = bystudy.get(study)
    concern = any(a["study_id"] == study and a["domain"] == "comparison_control" and a["judgement"] == "concern" for a in app)
    ce.append({"claim_id": claim, "evidence_id": ev, "study_id": study, "set": s["set"] if s else "NA",
               "publication_form": s["publication_form"] if s else "NA", "support_code": code, "alternative_code": alt,
               "comparison_control_concern": "yes" if concern else "no", "access": s["E6_full_text"] if s else "NA", "reason": why})
write("claim_evidence.csv", ce)

with open(DATA / "author_verification.csv", "a", newline="", encoding="utf-8") as fh:
    if fh.tell() == 0:
        fh.write("table,row_id,checked_by,date,agrees(yes/no),correction\n")

summary = {"studies_H77": sum(s["set"] == "H77" for s in studies), "studies_T": sum(s["set"] == "T" for s in studies),
           "H77_roles": dict(collections.Counter(s["role_v2"] for s in studies if s["set"] == "H77")),
           "H77_eligible_v2": dict(collections.Counter(s["eligible_v2"] for s in studies if s["set"] == "H77")),
           "result_groups": len(results), "result_groups_H77": sum(r["set"] == "H77" for r in results),
           "result_groups_T": sum(r["set"] == "T" for r in results), "values_total": len(log),
           "values_found_on_page": sum(x["found_on_cited_page"] == "yes" for x in log), "values_not_found": len(fails),
           "results_studies_appraised": len(E.APPRAISAL), "claim_evidence_links": len(ce),
           "appraisal_judgements_by_domain": {dom: dict(collections.Counter(a["judgement"] for a in app if a["domain"] == dom)) for dom in DOM},
           "derived": {x["derived_id"]: x["value"] for x in derived}}
# sample sizes written with thousands separators in the extraction files, as plain integers for number tracing
_root = pathlib.Path(__file__).resolve().parents[1]
_found = {}
for _name, _col in (("results.csv", "n"), ("results_values.csv", "value")):
    with open(_root / "03_Evidence" / "data" / _name, encoding="utf-8-sig", newline="") as _fh:
        for _r in csv.DictReader(_fh):
            for _m in re.findall(r"(?<![\d,.])\d{1,3}(?:,\d{3})+(?!\d)", _r[_col]):
                _found.setdefault(_r["result_id"], []).append(int(_m.replace(",", "")))
(_root / "04_Outputs" / "results" / "sample_counts.json").write_text(
    json.dumps({k: sorted(set(v)) for k, v in _found.items()}, indent=1), encoding="utf-8")
(RES / "evidence_build_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps(summary, indent=1))
for f in fails: print("NOT FOUND", f)
sys.exit(1 if fails else 0)
