#!/usr/bin/env python3
"""Reference forensics (MC20): resolve every DOI with doi.org content negotiation, compare titles and years,
and read Crossref update/retraction notices where Crossref is the registrar. Raw responses are archived.
No personal data is sent.
"""
import csv, difflib, json, pathlib, re, sys, time, urllib.request, urllib.error, urllib.parse
ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "03_Evidence" / "references" / "raw"; RAW.mkdir(parents=True, exist_ok=True)
BS = chr(92)
def items():
    """Entries of the final reference list built by 11_refs.py."""
    s = (ROOT / "01_Paper" / "refs.tex").read_text(encoding="utf-8")
    for it in s.split(BS + "bibitem{")[1:]:
        key, body = it.split("}", 1)
        body = body.split(BS + "end{thebibliography}")[0].strip()
        yield "refs.tex", key, body
def clean(s):
    s = re.sub(r"\['\"`^~=.]\{?(\w)\}?", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"[^a-z0-9]", "", s.lower())
def get(url, accept):
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "reference-check/1.0"})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 406): return e.code, None
            time.sleep(5 * (a + 1))
        except Exception:
            time.sleep(5 * (a + 1))
    return None, None
def cached(name, url, accept):
    f = RAW / name
    if f.exists(): return 200, f.read_bytes()
    st, b = get(url, accept)
    if b: f.write_bytes(b); time.sleep(0.4)
    return st, b
rows = []
for fn, key, body in items():
    lines = [l.strip() for l in body.split("\n") if l.strip()]
    title = ""
    if len(lines) > 1:
        title = re.sub(r",?\s*(in)?\s*$", "", lines[1]).rstrip(",")
    m = re.search(r"doi\.org/([^}\s]+)\}", body)
    doi = m.group(1) if m else ""
    yr = re.findall(r"\((?:[^()]*?,\s*)?((?:19|20)\d\d)\)", body)
    rec = {"key": key, "source": fn, "title_in_list": title, "year_in_list": yr[-1] if yr else "", "doi": doi,
           "resolved": "no DOI", "registered_title": "", "registered_year": "", "title_similarity": "", "update_notice": "NR", "flag": ""}
    if doi:
        safe = re.sub(r"[^A-Za-z0-9]", "_", doi)
        st, b = cached(f"csl_{safe}.json", "https://doi.org/" + urllib.parse.quote(doi, safe="/():;"), "application/vnd.citationstyles.csl+json")
        if b:
            try:
                j = json.loads(b)
                t = j.get("title") or ""
                t = t[0] if isinstance(t, list) else t
                y = ""
                for k in ("issued", "published", "published-online"):
                    if j.get(k, {}).get("date-parts") and j[k]["date-parts"][0][0]: y = str(j[k]["date-parts"][0][0]); break
                a, c = clean(title), clean(t)
                sim = difflib.SequenceMatcher(None, a, c).ratio()
                if c and (a.startswith(c) or c.startswith(a)): sim = max(sim, 0.95)
                rec.update(resolved="yes", registered_title=" ".join(t.split()), registered_year=y, title_similarity=f"{sim:.2f}")
                flags = []
                if sim < 0.85: flags.append("title mismatch")
                if y and rec["year_in_list"] and abs(int(y) - int(rec["year_in_list"])) > 1: flags.append("year differs")
                rec["flag"] = "; ".join(flags)
            except Exception as e:
                rec.update(resolved="unparsed", flag=type(e).__name__)
        else:
            rec.update(resolved=f"failed ({st})", flag="unresolved")
        if not doi.lower().startswith("10.48550") and not doi.lower().startswith("10.5281"):
            st, b = cached(f"crossref_{safe}.json", "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""), "application/json")
            if b:
                msg = json.loads(b).get("message", {})
                up = msg.get("updated-by") or msg.get("update-to") or []
                rec["update_notice"] = "; ".join(sorted({u.get("type", "?") for u in up})) or "none recorded"
            else:
                rec["update_notice"] = "not a Crossref record or not retrieved"
    rows.append(rec)
    print(key, rec["resolved"], rec["title_similarity"], rec["flag"], rec["update_notice"] if rec["update_notice"] not in ("NR", "none recorded") else "", flush=True)
out = ROOT / "03_Evidence" / "references" / "reference_ledger.csv"
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
import collections
s = {"references": len(rows), "with_doi": sum(bool(r["doi"]) for r in rows), "resolved": sum(r["resolved"] == "yes" for r in rows),
     "no_doi": sum(r["resolved"] == "no DOI" for r in rows), "flagged": [(r["key"], r["flag"]) for r in rows if r["flag"]],
     "update_notices": [(r["key"], r["update_notice"]) for r in rows if r["update_notice"] not in ("NR", "none recorded", "not a Crossref record or not retrieved")]}
(ROOT / "04_Outputs" / "results" / "reference_check_summary.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(json.dumps(s, indent=1))
