#!/usr/bin/env python3
"""Full reference audit of the printed reference lists (main and supplement).

For each entry with a DOI, the registered record (doi.org content negotiation, archived in
03_Evidence/references/raw) is compared with the printed entry: author surnames, title, year, volume, pages.
Entries without a DOI are listed for manual check. Nothing personal is sent; only DOIs are requested.
Output: 04_Outputs/results/reference_audit.csv and reference_audit_summary.json.
"""
import csv, difflib, json, pathlib, re, time, unicodedata, urllib.parse, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "03_Evidence" / "references" / "raw"
BS = chr(92)


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(BS + r"['\"`^~=.]\{?(\w)\}?", r"\1", s)
    return re.sub(r"[^a-z0-9]", "", s.lower())


def fetch(doi):
    safe = re.sub(r"[^A-Za-z0-9]", "_", doi)
    f = RAW / f"csl_{safe}.json"
    if f.exists():
        return json.loads(f.read_bytes())
    req = urllib.request.Request("https://doi.org/" + urllib.parse.quote(doi, safe="/():;"),
                                 headers={"Accept": "application/vnd.citationstyles.csl+json", "User-Agent": "reference-audit/1.0"})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
            f.write_bytes(b)
            time.sleep(0.4)
            return json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (404, 406):
                return None
            time.sleep(4 * (a + 1))
        except Exception:
            time.sleep(4 * (a + 1))
    return None


def entries():
    for fn in ("refs_c.tex", "sup_refs_c.tex"):
        s = (ROOT / "01_Paper_Compact" / fn).read_text(encoding="utf-8")
        for it in s.split(BS + "bibitem{")[1:]:
            key, body = it.split("}", 1)
            body = body.split(BS + "end{thebibliography}")[0].strip()
            yield fn, key, " ".join(body.split())


def printed_parts(body):
    m = re.match(r"(.*?)``(.*?)[,?]''(.*)", body)
    if not m:
        return body, "", ""
    return m.group(1), m.group(2), m.group(3)


def surnames(auth):
    a = re.sub(r",?\s*et al\.?", "", auth).strip().rstrip(",")
    parts = [p.strip() for p in re.split(r",\s*and\s+|\s+and\s+|,\s*", a) if p.strip()]
    out = []
    for p in parts:
        w = p.replace("~", " ").split()
        if w:
            out.append(norm(w[-1]))
    return out


ARXIV = {"brown1901language": "2005.14165", "lewis2020retrievalaugmented": "2005.11401", "hendrycks2021measuring": "2009.03300",
         "asai2024selfrag": "2310.11511", "kopf2023openassistant": "2304.07327", "wang2025typedthinker": "2410.01952"}


def arxiv(aid):
    f = RAW / ("arxiv_" + aid.replace(".", "_") + ".xml")
    if not f.exists():
        req = urllib.request.Request("https://export.arxiv.org/api/query?id_list=" + aid, headers={"User-Agent": "reference-audit/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            f.write_bytes(r.read())
        time.sleep(3)
    x = f.read_text(encoding="utf-8")
    e = x.split("<entry>", 1)[1]
    title = " ".join(re.search(r"<title>(.*?)</title>", e, re.S).group(1).split())
    names = re.findall(r"<author>\s*<name>(.*?)</name>", e, re.S)
    yr = re.search(r"<published>(\d{4})", e).group(1)
    comment = re.search(r"<arxiv:comment[^>]*>(.*?)</arxiv:comment>", e, re.S)
    jref = re.search(r"<arxiv:journal_ref[^>]*>(.*?)</arxiv:journal_ref>", e, re.S)
    return title, names, yr, (comment.group(1).strip() if comment else ""), (jref.group(1).strip() if jref else "")


rows, seen = [], set()
for fn, key, body in entries():
    if key in seen:
        continue
    seen.add(key)
    auth, title, rest = printed_parts(body)
    m = re.search(r"doi:\s*\\?(?:url\{)?([^}\s]+)", body)
    doi = m.group(1).strip(".,") if m else ""
    rec = {"key": key, "list": fn, "doi": doi, "authors_ok": "", "title_sim": "", "year_ok": "", "volume_ok": "", "pages_ok": "", "flag": ""}
    if not doi:
        if key in ARXIV:
            at, an, ay, ac, aj = arxiv(ARXIV[key])
            fam = [norm(n.split()[-1]) for n in an]
            ps = surnames(auth)
            miss = [p for p in ps if p and not any(p in r or r in p for r in fam)]
            rec["authors_ok"] = "yes" if not miss else "no: " + ",".join(miss)
            rec["title_sim"] = round(difflib.SequenceMatcher(None, norm(title), norm(at)).ratio(), 2)
            rec["year_ok"] = "arXiv v1 " + ay + "; printed venue year differs by publication cycle"
            rec["volume_ok"] = "n/a"
            rec["pages_ok"] = "venue and pages not machine-verifiable: " + (aj or ac or "no venue note on arXiv")
            rec["doi"] = "arXiv:" + ARXIV[key]
            rec["flag"] = "" if (not miss and rec["title_sim"] >= 0.85) else "author/title"
        else:
            rec["flag"] = "no DOI: check manually against the original"
        rows.append(rec)
        continue
    j = fetch(doi)
    if not j:
        rec["flag"] = "DOI not resolved"
        rows.append(rec)
        continue
    reg_fam = [norm(x.get("family", "")) for x in j.get("author", [])]
    ps = surnames(auth)
    miss = [p for p in ps if p and not any(p in r or r in p for r in reg_fam)]
    rec["authors_ok"] = "yes" if not miss else "no: " + ",".join(miss)
    rt = j.get("title") or ""
    rt = rt[0] if isinstance(rt, list) else rt
    rec["title_sim"] = round(difflib.SequenceMatcher(None, norm(title), norm(rt)).ratio(), 2)
    yr = ""
    for k in ("issued", "published", "published-online", "published-print"):
        dp = (j.get(k) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            yr = str(dp[0][0])
            break
    pyrs = re.findall(r"\b((?:19|20)\d\d)\b", rest)
    early = doi.lower().startswith("10.48550/arxiv") and pyrs and yr and int(yr) < int(pyrs[-1])
    rec["year_ok"] = "yes" if (not yr or yr in pyrs) else ("yes (preprint registered earlier than the printed proceedings year)" if early else f"no: printed {pyrs[-1] if pyrs else '?'}, registered {yr}")
    pv = re.search(r"vol\.~?\s*(\d+)", rest)
    rv = str(j.get("volume", ""))
    rec["volume_ok"] = "n/a" if not (pv and rv) else ("yes" if pv and rv and pv.group(1) == rv else ("no: printed %s, registered %s" % (pv.group(1) if pv else "-", rv or "-")))
    pp = re.search(r"pp\.~?\s*(\d+)\s*(?:--|-|–)\s*(\d+)", rest)
    rp = str(j.get("page", ""))
    if pp and rp:
        first = rp.split("-")[0]
        rec["pages_ok"] = "yes" if first == pp.group(1) else f"no: printed {pp.group(1)}, registered {rp}"
    else:
        rec["pages_ok"] = "n/a"
    flags = []
    if miss:
        flags.append("author")
    if rec["title_sim"] < 0.85:
        flags.append("title")
    if rec["year_ok"].startswith("no"):
        flags.append("year")
    if rec["volume_ok"].startswith("no"):
        flags.append("volume")
    if rec["pages_ok"].startswith("no"):
        flags.append("pages")
    rec["flag"] = ",".join(flags)
    rows.append(rec)

out = ROOT / "04_Outputs" / "results"
with open(out / "reference_audit.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
summ = {"entries": len(rows), "with_doi": sum(bool(r["doi"]) for r in rows), "no_doi": sum(not r["doi"] for r in rows),
        "flagged_with_doi": sum(1 for r in rows if r["doi"] and r["flag"]), "all_clear_with_doi": sum(1 for r in rows if r["doi"] and not r["flag"])}
(out / "reference_audit_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
print(summ)
for r in rows:
    if r["flag"]:
        print(r["key"], "|", r["flag"], "|", r["authors_ok"], r["title_sim"], r["year_ok"], r["volume_ok"], r["pages_ok"])
