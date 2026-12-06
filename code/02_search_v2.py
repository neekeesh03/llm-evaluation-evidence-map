#!/usr/bin/env python3
"""Version-2 successor search (protocol v2). Queries OpenAlex and arXiv, archives every raw response.

Run from anywhere:  python 02_search_v2.py
Re-running skips pages already archived, so the frozen raw files are never overwritten.
"""
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request
import urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "03_Evidence" / "search_v2"
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
LOG = OUT / "request_log.tsv"
UA = {"User-Agent": "review-coverage-audit/2.0"}
FROM, TO = "2017-01-01", "2026-12-04"
LM = '("language model" OR "language models")'

OPENALEX = {
    "R1": f'("chain-of-thought" OR "reasoning trace") AND (faithfulness OR faithful) AND {LM}',
    "R2": f'("self-correction" OR "self-verification" OR "process reward model") AND reasoning AND {LM}',
    "F1": f'(factuality OR hallucination) AND ("atomic facts" OR "fact verification" OR "evaluation metric") AND {LM}',
    "F2": f'("citation correctness" OR attributable OR "attribution evaluation") AND {LM}',
    "E1": '("LLM-as-a-judge" OR "LLM judge" OR "LLM judges" OR "LLM-based evaluator")',
    "E2": f'("construct validity" OR "benchmark contamination" OR "data contamination") AND {LM}',
    "E3": f'("selective prediction" OR abstention OR "confidence calibration") AND {LM}',
    "G1": '"retrieval-augmented generation" AND ("evaluation framework" OR "evaluation benchmark")',
    "G2": '"retrieval-augmented" AND ("context utilization" OR "sufficient context" OR "context sufficiency" OR "context attribution")',
}


def ax(*groups):
    """arXiv boolean: AND of OR-groups over abstracts."""
    return " AND ".join("(" + " OR ".join(f'abs:"{t}"' for t in g) + ")" for g in groups)


LMX = ["language model", "language models"]
ARXIV = {
    "R1": ax(["chain-of-thought", "reasoning trace"], ["faithfulness", "faithful"], LMX),
    "R2": ax(["self-correction", "self-verification", "process reward model"], ["reasoning"], LMX),
    "F1": ax(["factuality", "hallucination"], ["atomic facts", "fact verification", "evaluation metric"], LMX),
    "F2": ax(["citation correctness", "attributable", "attribution evaluation"], LMX),
    "E1": ax(["LLM-as-a-judge", "LLM judge", "LLM judges", "LLM-based evaluator"]),
    "E2": ax(["construct validity", "benchmark contamination", "data contamination"], LMX),
    "E3": ax(["selective prediction", "abstention", "confidence calibration"], LMX),
    "G1": ax(["retrieval-augmented generation"], ["evaluation framework", "evaluation benchmark"]),
    "G2": ax(["retrieval-augmented"], ["context utilization", "sufficient context", "context sufficiency", "context attribution"]),
}


def log(*fields):
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write("\t".join(str(f) for f in fields) + "\n")


def fetch(url, tries=5, wait=3.0):
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            log(dt.datetime.now(dt.timezone.utc).isoformat(), "ERROR", e.code, f"attempt={attempt}", url)
            after = int(e.headers.get("Retry-After") or 0)
            if e.code == 429 and after > 600:  # quota exhausted: respect it, stop, re-run later
                log(dt.datetime.now(dt.timezone.utc).isoformat(), "QUOTA", f"retry_after_s={after}", url)
                return None, None
            time.sleep(wait * attempt * (4 if e.code in (429, 503) else 1))
        except Exception as e:  # network errors are logged and retried
            log(dt.datetime.now(dt.timezone.utc).isoformat(), "ERROR", type(e).__name__, f"attempt={attempt}", url)
            time.sleep(wait * attempt)
    return None, None


def openalex():
    for qid, q in OPENALEX.items():
        cursor, page = "*", 0
        while cursor:
            page += 1
            f = RAW / f"openalex_{qid}_p{page:03d}.json"
            if f.exists():
                data = json.loads(f.read_text(encoding="utf-8"))
            else:
                params = {
                    "filter": f"title_and_abstract.search:{q},from_publication_date:{FROM},"
                              f"to_publication_date:{TO},language:en",
                    "per-page": "200",
                    "cursor": cursor,
                    "select": "id,doi,title,publication_year,publication_date,type,language,cited_by_count,"
                              "abstract_inverted_index,primary_location,ids,is_retracted",
                }
                url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
                status, body = fetch(url)
                if body is None:
                    log(dt.datetime.now(dt.timezone.utc).isoformat(), "TRUNCATED", "openalex", qid, page)
                    break
                f.write_bytes(body)
                data = json.loads(body)
                log(dt.datetime.now(dt.timezone.utc).isoformat(), "OK", status, f.name, url)
                time.sleep(0.3)
            meta = data.get("meta", {})
            if page == 1:
                print("openalex", qid, "count", meta.get("count"), flush=True)
            cursor = meta.get("next_cursor") if data.get("results") else None


def arxiv():
    from defusedxml import ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/"}
    for qid, q in ARXIV.items():
        start, total, page = 0, None, 0
        full = f"({q}) AND submittedDate:[201701010000 TO 202612042359]"
        while total is None or start < total:
            page += 1
            f = RAW / f"arxiv_{qid}_p{page:03d}.xml"
            if f.exists():
                body = f.read_bytes()
            else:
                url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
                    {"search_query": full, "start": start, "max_results": 200,
                     "sortBy": "submittedDate", "sortOrder": "ascending"})
                ok = False
                for retry in range(4):  # arXiv sometimes returns an empty page; retry before accepting
                    status, body = fetch(url, wait=5.0)
                    if body is None:
                        break
                    root = ET.fromstring(body)
                    n = len(root.findall("a:entry", ns))
                    t = int(root.findtext("o:totalResults", "0", ns))
                    if n or t <= start:
                        ok = True
                        break
                    log(dt.datetime.now(dt.timezone.utc).isoformat(), "EMPTY_PAGE", qid, start, f"retry={retry}")
                    time.sleep(10)
                if not ok:
                    log(dt.datetime.now(dt.timezone.utc).isoformat(), "TRUNCATED", "arxiv", qid, start)
                    print("arxiv", qid, "TRUNCATED at", start, flush=True)
                    break
                f.write_bytes(body)
                log(dt.datetime.now(dt.timezone.utc).isoformat(), "OK", status, f.name, url)
                time.sleep(3.2)
            root = ET.fromstring(body)
            total = int(root.findtext("o:totalResults", "0", ns))
            got = len(root.findall("a:entry", ns))
            if page == 1:
                print("arxiv", qid, "count", total, flush=True)
            if not got:
                break
            start += got


if __name__ == "__main__":
    which = sys.argv[1:] or ["openalex", "arxiv"]
    if "openalex" in which:
        openalex()
    if "arxiv" in which:
        arxiv()
    print("done")
