"""Offline integrity tests. --reports also re-opens result pages in the update cache."""
from argparse import ArgumentParser
import collections
import hashlib
import re
import unicodedata
from urllib.parse import urlparse
import pymupdf
if __package__:
    from .build import HERE,read,id_of,identity,file_for
    from .compare import compare,compare_markdown,search
    from .features import extract_pdf
    from .sources import CACHE
else:
    from build import HERE,read,id_of,identity,file_for
    from compare import compare,compare_markdown,search
    from features import extract_pdf
    from sources import CACHE

def verify(reports=False, full=False, no_local=False):
    rows=read("catalog.json")
    raw=read("data/results.json")
    topics={(i["year"],i["problem"]):i for i in read("topics.json")}
    authors={identity(a):a for a in read("authors.json")}
    assert len(rows)==len(raw)==len({r["id"] for r in rows})
    assert len({a['sha256'] for a in authors.values()})==len(authors)
    assert len(topics)>=148
    assert set(topics)>=set((2023,x) for x in 'ABCDEFYZ')
    for k,t in topics.items():
        assert t["portal_url"].startswith("https://www.comap.org/") and t["topic_zh"]
    docs={}
    if reports:
        reports_by_url={v:CACHE/'pdfs'/k for k,v in read("tmp/sources.json").items()}
    for row in rows:
        assert row['verified'] and id_of(row)==row["id"]
        assert (row["year"],row["problem"]) in topics and row["award"] in {"Outstanding Winner","Finalist","Meritorious Winner"}
        url,position=row["source_url"].split("#page=")
        assert urlparse(url).hostname in ("contest.comap.com","www.contest.comap.com")
        assert position.isdigit()
        if reports:
            if url not in docs:
                docs[url]=pymupdf.open(reports_by_url[url])
            page=docs[url][int(position)-1]
            text=page.get_text("text")
            assert re.search(r"(?<!\d)"+row['team']+r"(?!\d)",text),row["id"]
            assert row["award"].split()[0].lower() in text.lower(),row["id"]
        if row["archive_url"]:
            assert row["archive_url"].startswith("https://github.com/")
            assert row["team"] in row["archive_url"]
        if row["features"]:
            f=row["features"]
            assert f["pages"]>=10 and len(f["sections"])>=2
            assert set(f["section_pages"])==set(f["sections"])
            assert all(1<=v<=f["pages"] for v in f['section_pages'].values() if v)
            assert set(f["method_pages"])==set(f["methods"])
            assert all(1<=v<=f["pages"] for pages in f["method_pages"].values() for v in pages)
        entry=authors.get(identity(row))
        if entry:
            assert row["pdf_url"].startswith("https://github.com/"+entry["repo"]+"/blob/")
            if entry.get("index_only"):
                assert not row["local_path"] and not row["features"]
                continue
            if no_local:
                continue
            path=file_for(row)
            assert path==HERE.parent/row["local_path"]
            assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256'],path
            with pymupdf.open(path) as d:
                if row["team"]!="2413552":
                    assert row["team"] in d[0].get_text(),row["id"]
                if row["features"]:
                    assert row["features"]["pages"]==len(d)
                    if full:
                        assert extract_pdf(path,row["title"])==row["features"],row["id"]
            if entry.get("license_path"):
                assert (HERE/'output'/'notices'/(row["team"]+".txt")).is_file()
    for d in docs.values():
        d.close()
    counts=collections.Counter(r["award"] for r in rows if r["year"]<=2026)
    assert counts["Outstanding Winner"]==629,counts
    assert len(search(year=2025,problem='C',award='O',limit=None))==18
    assert len(search(year=2026,problem='C',award='O',limit=None))==19
    assert len(search(year=2023,problem='Y',award='O'))==2
    assert len(search(year=2023,problem='Z',award='O'))==3
    for p in "ABCDEF":
        out=compare({"sections":["summary","model"],"methods":["Monte Carlo"]},p)
        assert out["n"]>=4 and len(out["examples"])==3
        assert all(r["problem"]==p for r in out["examples"])
        assert all(0<=v["rate"]<=1 for v in out["sections"].values())
        assert "官方赛果" in compare_markdown(out)
        for v in out["metrics"].values():
            assert v["q1"]<=v["median"]<=v["q3"] and v["value"] is None
    assert compare({},"Y")["n"]==0
    assert compare({},"C",ids=["2510006"])["n"]==1
    assert compare({"team":"2510006"},"C",ids=["2510006"])["n"]==0
    assert "2014-C-28228" not in compare({},"C")["sample_ids"]
    assert compare({},"C",ids=["28228"])["n"]==1
    assert not any(x["award"]=="Outstanding Winner" for x in search("39160",problem="C",year=2015))
    print(f"OK | {len(rows)} verified results | {len(topics)} problems | {len(authors)} team sources | {len(docs)} reports checked")
    print("Specific checks: C temporal boundary, O/F split, Y/Z, self exclusion, missing values, quantiles, Markdown.")
    print("Counts before 2027:",dict(counts))
if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--reports",action="store_true")
    p.add_argument("--full",action="store_true")
    p.add_argument("--no-local",action="store_true")
    a=p.parse_args()
    verify(a.reports,a.full,a.no_local)

