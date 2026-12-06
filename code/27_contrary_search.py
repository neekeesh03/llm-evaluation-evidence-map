#!/usr/bin/env python3
"""Targeted search for contrary or conditional evidence (written for the second review round, 6 December 2026).

Eight queries, two per claim that evidence can bear on (C1-C4), each phrased to find studies that report a null,
opposite or condition-dependent result for the relation in the claim. arXiv API (OpenAlex's free daily budget was exhausted), records from 2017 on,
relevance ranked, 25 records per query. Every request, the returned metadata and the retrieval date are archived.
Screening of the returned titles and abstracts is done afterwards and recorded in contrary_screen.csv (this script
only retrieves). An API key can be set in OPENALEX_API_KEY; without one the shared free budget is used.
Output: 03_Evidence/contrary_search/{requests.csv, records.csv}
"""
import csv, re, pathlib, time, urllib.parse, urllib.request, datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "03_Evidence" / "contrary_search"
FILTER = "from_publication_date:2017-01-01,language:en"
Q = {
    "C1": ['all:"chain-of-thought" AND all:unfaithful AND all:explanations',
           'all:"chain-of-thought" AND all:faithfulness AND (all:causal OR all:perturbation)'],
    "C2": ['all:citation AND all:attribution AND all:"retrieval-augmented" AND all:correctness',
           'all:"citation precision" AND all:"factual precision"'],
    "C3": ['all:retrieval AND all:relevance AND all:utility AND all:"language models"',
           'all:"sufficient context" OR (all:"position" AND all:"retrieved passages" AND all:"language models")'],
    "C4": ['all:benchmark AND all:"prompt format" AND all:sensitivity AND all:"language models"',
           'all:evaluation AND all:"scoring" AND all:ranking AND all:robustness AND all:"language models"'],
}


def get(q):
    """arXiv API (the OpenAlex free daily budget was exhausted on 6 December 2026); same queries, 25 records each."""
    p = {"search_query": q, "start": "0", "max_results": "25",
         "sortBy": "relevance"}
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(p)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "review-contrary-search"}), timeout=90) as r:
        xml = r.read().decode("utf-8")
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        g = lambda tag: re.sub(r"\s+", " ", (re.search(r"<%s[^>]*>(.*?)</%s>" % (tag, tag), e, re.S) or [0, ""])[1]).strip()
        out.append({"id": g("id"), "title": g("title"), "year": int(g("published")[:4] or 0), "abstract": g("summary")})
    total = re.search(r"<opensearch:totalResults[^>]*>(\d+)", xml)
    return [w for w in out if w["year"] >= 2017], int(total.group(1)) if total else -1, url


OUT.mkdir(parents=True, exist_ok=True)
reqs, recs = [], []
for claim, qs in Q.items():
    for qi, q in enumerate(qs, 1):
        res, total, url = get(q)
        reqs.append({"claim": claim, "query_id": f"{claim}-{qi}", "query": q, "source": "arXiv API", "url": url, "per_page": 25,
                     "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "returned": len(res), "total_matches": total})
        for rank, w in enumerate(res, 1):
            recs.append({"claim": claim, "query_id": f"{claim}-{qi}", "rank": rank, "arxiv_id": w["id"], "year": w["year"], "title": w["title"],
                         "abstract": w["abstract"]})
        time.sleep(4)
for name, rows in (("requests.csv", reqs), ("records.csv", recs)):
    with open(OUT / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
print(len(reqs), "requests,", len(recs), "records,", len({r["arxiv_id"] for r in recs}), "unique")
