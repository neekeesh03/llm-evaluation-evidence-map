#!/usr/bin/env python3
"""Reconstructed OpenAlex search for the historical discovery (written for review comment 3).

The original ordered request syntax was not preserved, so this is a NEW search within the six historical clusters
(T1 reasoning, T2 hallucination, T3 evaluation, T4 RAG, supporting, background), with the same limits: OpenAlex,
English, from 2017-01-01. Every query string, filter, date and page is logged and the complete returned metadata is
archived. It does not reproduce the original queries and does not replace H77.

Needs an OpenAlex API key (free, the user's own): set the environment variable OPENALEX_API_KEY. Without a key the
service refuses requests once its shared free budget is used up. Use --dry-run to list the planned requests only.

Output (03_Evidence/search_reconstruction/): requests.csv, records.csv, raw/*.json, comparison.json.
"""
import csv, json, os, pathlib, sys, time, urllib.parse, urllib.request, urllib.error, datetime, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "03_Evidence" / "search_reconstruction"
RAW = OUT / "raw"
FILTER = "from_publication_date:2017-01-01,language:en"
PER_PAGE = 200
MAX_PAGES = 3
CLUSTERS = {
    "T1_reasoning": ["chain-of-thought reasoning faithfulness large language models",
                     "intermediate reasoning steps evaluation large language models",
                     "self-correction reasoning large language models"],
    "T2_hallucination": ["hallucination factuality evaluation large language models",
                         "factual precision attribution citation language models"],
    "T3_evaluation": ["benchmark validity large language model evaluation",
                      "LLM-as-a-judge evaluation reliability",
                      "scoring protocol sensitivity language model benchmark"],
    "T4_rag": ["retrieval-augmented generation evaluation",
               "retrieved context sufficiency relevance language model answers"],
    "supporting": ["calibration uncertainty language model evaluation"],
    "background": ["large language models survey"],
}


def plan():
    for cl, qs in CLUSTERS.items():
        for q in qs:
            for page in range(1, MAX_PAGES + 1):
                yield cl, q, page


def url(q, page):
    p = {"search": q, "filter": FILTER, "per-page": PER_PAGE, "page": page}
    key = os.environ.get("OPENALEX_API_KEY", "")
    if key:
        p["api_key"] = key
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(p)


def norm_title(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def main():
    if "--dry-run" in sys.argv:
        for cl, q, page in plan():
            print(cl, "|", q, "| page", page, "|", FILTER)
        return
    if not os.environ.get("OPENALEX_API_KEY"):
        sys.exit("Set OPENALEX_API_KEY (a free key of your own) before running; see the docstring.")
    RAW.mkdir(parents=True, exist_ok=True)
    reqs, recs = [], {}
    for cl, q, page in plan():
        u = url(q, page)
        req = urllib.request.Request(u, headers={"User-Agent": "evidence-map-reconstruction/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                body = r.read()
        except urllib.error.HTTPError as e:
            reqs.append({"cluster": cl, "query": q, "page": page, "filter": FILTER, "date": datetime.date.today().isoformat(),
                         "status": e.code, "returned": 0})
            if e.code == 429:
                break
            continue
        name = f"{cl}_{re.sub(r'[^a-z0-9]+', '_', q.lower())[:40]}_p{page}.json"
        (RAW / name).write_bytes(body)
        j = json.loads(body)
        res = j.get("results", [])
        reqs.append({"cluster": cl, "query": q, "page": page, "filter": FILTER, "date": datetime.date.today().isoformat(),
                     "status": 200, "returned": len(res), "total_matches": j.get("meta", {}).get("count")})
        for w in res:
            wid = w.get("id")
            e = recs.setdefault(wid, {"openalex_id": wid, "doi": w.get("doi") or "", "title": w.get("title") or "",
                                      "year": w.get("publication_year"), "clusters": set()})
            e["clusters"].add(cl)
        time.sleep(0.3)
        if len(res) < PER_PAGE:
            continue
    with open(OUT / "requests.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=sorted({k for r in reqs for k in r}))
        w.writeheader()
        w.writerows(reqs)
    with open(OUT / "records.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["openalex_id", "doi", "title", "year", "clusters"])
        w.writeheader()
        for e in recs.values():
            w.writerow({**e, "clusters": ";".join(sorted(e["clusters"]))})
    # comparison with the historical discovery and with H77
    old = list(csv.DictReader(open(ROOT / "03_Evidence" / "screening_historical" / "stage1_raw_corpus.csv", encoding="utf-8-sig")))
    old_ids = {r["OpenAlex ID"].strip() for r in old if r["OpenAlex ID"]}
    old_titles = {norm_title(r["Title"]) for r in old}
    studies = [s for s in csv.DictReader(open(ROOT / "03_Evidence" / "data" / "studies.csv", encoding="utf-8-sig")) if s["set"] == "H77"]
    new_ids = {i.rsplit("/", 1)[-1] for i in recs}
    new_titles = {norm_title(e["title"]) for e in recs.values()}
    h77_found = sum(norm_title(s["title"]) in new_titles for s in studies)
    cmp = {"reconstructed_unique_records": len(recs), "historical_raw_records": len(old),
           "reconstructed_in_historical": sum(1 for i in new_ids if i in {x.rsplit('/', 1)[-1] for x in old_ids}),
           "historical_found_by_title": sum(1 for t in old_titles if t in new_titles),
           "h77_studies": len(studies), "h77_found_by_title": h77_found}
    (OUT / "comparison.json").write_text(json.dumps(cmp, indent=1), encoding="utf-8")
    print(cmp)


if __name__ == "__main__":
    main()
