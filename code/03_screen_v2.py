#!/usr/bin/env python3
"""Deduplicate the version-2 arXiv records, apply the rule screen of protocol v2 section 5,
and measure overlap with the historical archive, the H77 map and the sentinel set T.

Candidate flags are NOT inclusion decisions. Writes CSVs to 03_Evidence/search_v2/ and a JSON summary
to 04_Outputs/results/search_v2_summary.json.
"""
import collections
import csv
import json
import pathlib
import re

from defusedxml import ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
EV = ROOT / "03_Evidence"
RAW = EV / "search_v2" / "raw"
RES = ROOT / "04_Outputs" / "results"
RES.mkdir(parents=True, exist_ok=True)
csv.field_size_limit(10**9)
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom",
      "o": "http://a9.com/-/spec/opensearch/1.1/"}
DOMAIN = {"R1": "reasoning", "R2": "reasoning", "F1": "factuality", "F2": "factuality", "E1": "evaluation",
          "E2": "evaluation", "E3": "evaluation", "G1": "rag", "G2": "rag"}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def arxiv_id(s):
    m = re.search(r"(\d{4}\.\d{4,5})", s or "")
    return m.group(1) if m else ""


def load_csv(p):
    with p.open(encoding="utf-8", errors="ignore") as fh:
        return list(csv.DictReader(fh))


# ---------- parse raw arXiv pages
records, per_query, reported = {}, collections.defaultdict(set), {}
for f in sorted(RAW.glob("arxiv_*.xml")):
    qid = f.name.split("_")[1]
    root = ET.fromstring(f.read_bytes())
    reported[qid] = int(root.findtext("o:totalResults", "0", NS))
    for e in root.findall("a:entry", NS):
        aid = arxiv_id(e.findtext("a:id", "", NS))
        title = " ".join(e.findtext("a:title", "", NS).split())
        if not aid:
            continue
        per_query[qid].add(aid)
        if aid not in records:
            records[aid] = {
                "arxiv_id": aid, "title": title,
                "abstract": " ".join(e.findtext("a:summary", "", NS).split()),
                "published": e.findtext("a:published", "", NS)[:10],
                "doi": e.findtext("x:doi", "", NS) or "",
                "journal_ref": " ".join((e.findtext("x:journal_ref", "", NS) or "").split()),
                "queries": set(),
            }
        records[aid]["queries"].add(qid)

hits_total = sum(len(v) for v in per_query.values())
# second-stage dedup on normalised title (different arXiv IDs, same title)
by_title = collections.defaultdict(list)
for r in records.values():
    by_title[norm(r["title"])].append(r["arxiv_id"])
dup_title = {k: v for k, v in by_title.items() if len(v) > 1}
drop = {a for v in dup_title.values() for a in sorted(v)[1:]}
for v in dup_title.values():
    keep = sorted(v)[0]
    for a in sorted(v)[1:]:
        records[keep]["queries"] |= records[a]["queries"]
unique = {a: r for a, r in records.items() if a not in drop}

# ---------- rule screen (metadata only)
LLM = re.compile(r"\b(large language models?|language models?|llms?|gpt-?\d|chatgpt|llama|retrieval[- ]augmented)\b", re.I)
EVAL = re.compile(r"\b(evaluat\w+|benchmark\w*|metric\w*|measur\w+|assess\w+|audit\w*|judg\w+|calibrat\w+|verif\w+|"
                  r"faithful\w*|factual\w*|hallucinat\w+|attribut\w+)\b", re.I)
RELATION = re.compile(r"\b(chain[- ]of[- ]thought|reasoning|factual\w*|hallucinat\w+|ground\w+|attribut\w+|citation\w*|"
                      r"benchmark\w*|contaminat\w+|judge\w*|calibrat\w+|abstention|selective prediction|retriev\w+)\b", re.I)
for r in unique.values():
    text = r["title"] + " " + r["abstract"]
    reasons = []
    if not ("2017-01-01" <= r["published"] <= "2026-12-04"):
        reasons.append("E2_date")
    if not LLM.search(text):
        reasons.append("E3_no_LLM_term")
    if not EVAL.search(text):
        reasons.append("E4_no_evaluation_term")
    elif not RELATION.search(text):
        reasons.append("E4_no_domain_term")
    r["rule_status"] = "candidate" if not reasons else "not_established_from_metadata"
    r["rule_reasons"] = ";".join(reasons)

# ---------- overlap with historical archive and H77
hist = {s: load_csv(EV / "screening_historical" / f"{s}.csv")
        for s in ["stage1_raw_corpus", "stage7_final_included", "FINAL_CORPUS_CLEAN"]}
em = [r for r in load_csv(EV / "data" / "evidence_map_77_historical.csv") if r["Study ID"].startswith("FINAL")]
hist_titles = {norm(r.get("Title")) for r in hist["stage1_raw_corpus"]}
hist_ids = {arxiv_id(r.get("DOI")) for r in hist["stage1_raw_corpus"] if "arxiv" in (r.get("DOI") or "").lower()}
h77_titles = {norm(r["Title"]) for r in em}
h77_ids = {arxiv_id(r["Persistent identifier"]) for r in em if "arxiv" in r["Persistent identifier"].lower()}
for r in unique.values():
    t = norm(r["title"])
    r["in_historical_raw"] = int(t in hist_titles or r["arxiv_id"] in hist_ids)
    r["in_H77"] = int(t in h77_titles or r["arxiv_id"] in h77_ids)

# H77 members that have an arXiv identity (denominator for known-item recovery of H77)
h77_with_arxiv = [r for r in em if "arxiv" in (r["Persistent identifier"] + r["Source URL"]).lower()]
uni_titles = {norm(r["title"]) for r in unique.values()}
h77_recovered = [r["Study ID"] for r in em
                 if norm(r["Title"]) in uni_titles
                 or (arxiv_id(r["Persistent identifier"]) in unique and "arxiv" in r["Persistent identifier"].lower())]

# ---------- sentinel recovery
SENTINEL = {
    "S01": "evaluatinglargelanguagemodelsforaccuracyincentivizeshallucinations",
    "S02": "factecausalityinspired", "S03": "towardsfaithfullyinterpretablenlpsystems",
    "S04": "languagemodelsdontalwayssaywhattheythink", "S05": "measuringfaithfulnessinchainofthoughtreasoning",
    "S06": "enablinglargelanguagemodelstogeneratetextwithcitations", "S07": "ragasautomatedevaluationofretrievalaugmentedgeneration",
    "S08": "aresanautomatedevaluationframework", "S09": "sufficientcontextanewlens", "S10": "holisticevaluationoflanguagemodels",
    "S11": "measuringwhatmattersconstructvalidity", "S12": "selfcheckgpt", "S13": "judgingllmasajudgewithmtbench",
    "S14": "languagemodelsmostlyknowwhattheyknow",
}
sent = {}
for sid, key in SENTINEL.items():
    hits = [r for r in unique.values() if norm(r["title"]).startswith(key)]
    sent[sid] = {"recovered_in_U2": bool(hits),
                 "arxiv_ids": [r["arxiv_id"] for r in hits],
                 "queries": sorted({q for r in hits for q in r["queries"]})}

# ---------- write
fields = ["arxiv_id", "published", "title", "queries", "rule_status", "rule_reasons", "in_historical_raw", "in_H77",
          "doi", "journal_ref"]
with (EV / "search_v2" / "U2_candidate_ledger.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for a in sorted(unique):
        row = dict(unique[a]); row["queries"] = ";".join(sorted(row["queries"])); w.writerow(row)
with (EV / "search_v2" / "U2_duplicates.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["normalised_title", "arxiv_ids"])
    for k, v in sorted(dup_title.items()):
        w.writerow([k, ";".join(sorted(v))])

log = (EV / "search_v2" / "request_log.tsv").read_text(encoding="utf-8").splitlines()
domains = collections.Counter()
for r in unique.values():
    for d in {DOMAIN[q] for q in r["queries"]}:
        domains[d] += 1
only = {q: sum(1 for r in unique.values() if r["queries"] == {q}) for q in per_query}
summary = {
    "source": "arXiv API only (OpenAlex quota refused; see protocol deviation D1)",
    "openalex_pages_obtained": len(list(RAW.glob("openalex_*.json"))),
    "arxiv_pages": len(list(RAW.glob("arxiv_*.xml"))),
    "arxiv_truncated_queries": sum(1 for line in log if "\tTRUNCATED\tarxiv" in line),
    "reported_total_by_query": reported,
    "retrieved_by_query": {q: len(v) for q, v in per_query.items()},
    "unique_to_query": only,
    "query_hits_total": hits_total,
    "unique_arxiv_ids": len(records),
    "title_duplicate_records_removed": len(drop),
    "unique_records_U2": len(unique),
    "records_by_domain_multilabel": dict(domains),
    "rule_candidates": sum(r["rule_status"] == "candidate" for r in unique.values()),
    "rule_not_established": sum(r["rule_status"] != "candidate" for r in unique.values()),
    "rule_reason_counts": dict(collections.Counter(x for r in unique.values() for x in r["rule_reasons"].split(";") if x)),
    "U2_in_historical_raw": sum(r["in_historical_raw"] for r in unique.values()),
    "U2_not_in_historical_raw": sum(1 - r["in_historical_raw"] for r in unique.values()),
    "U2_candidates_published_after_20260526": sum(r["rule_status"] == "candidate" and r["published"] > "2026-05-26" for r in unique.values()),
    "U2_candidates_not_in_historical_raw_published_on_or_before_20260526": sum(
        r["rule_status"] == "candidate" and r["published"] <= "2026-05-26" and not r["in_historical_raw"] for r in unique.values()),
    "H77_total": len(em),
    "H77_with_arxiv_identity": len(h77_with_arxiv),
    "H77_recovered_in_U2": len(h77_recovered),
    "H77_recovered_ids": h77_recovered,
    "sentinels": sent,
    "sentinels_recovered": sum(v["recovered_in_U2"] for v in sent.values()),
    "sentinels_total": len(sent),
}
(RES / "search_v2_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k not in ("H77_recovered_ids", "sentinels")}, indent=1))
for s, v in sent.items():
    print(s, v["recovered_in_U2"], v["queries"])
