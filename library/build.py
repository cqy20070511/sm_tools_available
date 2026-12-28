"""Build or update the study catalog. Default mode works entirely offline."""
from __future__ import annotations
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote
if __package__:
    from . import archives, official, sources
    from .features import extract_pdf
else:
    import archives, official, sources
    from features import extract_pdf
HERE=sources.HERE

def read(file):
    return json.loads((HERE/file).read_text(encoding="utf-8"))

def save(file,obj):
    dest=HERE/file
    dest.parent.mkdir(exist_ok=True,parents=True)
    temp=dest.with_suffix(dest.suffix+".partial")
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temp.replace(dest)

def translate(topics):
    for line in (HERE/"topics_zh.txt").read_text(encoding="utf8").splitlines():
        year,names=line.split(" ",1)
        keys=sorted(key for key in topics if key[0]==int(year))
        assert len(keys)==len(names.split("|")),year
        for key,zh in zip(keys,names.split("|")):
            topics[key]["topic_zh"]=zh
    for it in topics.values():
        it.setdefault("topic_zh",it["problem_title"])

def identity(it):
    return (it["year"],it["problem"],it["team"])

def id_of(it):
    return "{}-{}-{}".format(*identity(it))

def file_for(it):
    return HERE/"output"/"pdf"/(id_of(it)+".pdf")

def fetch_authors(authors):
    """Only the curated, pinned author documents in authors.json. No mirror retrieval."""
    for it in authors:
        if it.get("index_only"):
            continue
        for name,file,expected in [
            (it.get("license_path"),HERE/"output"/"notices"/(it["team"]+".txt"),""),
            (it["file"],file_for(it),it["sha256"])]:
            if not name or file.is_file():
                continue
            url=f"https://raw.githubusercontent.com/{it['repo']}/{it['commit']}/{quote(name)}"
            temp=sources.CACHE/"restore"/file.name
            data=sources.public_get(url,temp,kind="pdf" if expected else "text")
            if expected and hashlib.sha256(data).hexdigest()!=expected:
                raise ValueError(f"Unexpected file from {url}, not installed.")
            file.parent.mkdir(parents=True,exist_ok=True)
            temp.replace(file)

def author_features(authors):
    result={}
    for it in authors:
        path=file_for(it)
        if it.get("index_only") or it['team']=='2514137':
            continue
        if not path.exists():
            raise FileNotFoundError(f"{path}. Rebuild only after restoring the local author copies.")
        if hashlib.sha256(path.read_bytes()).hexdigest()!=it["sha256"]:
            raise ValueError("File changed: "+str(path))
        result[id_of(it)]=extract_pdf(path,it["title"])
    return result

def assemble(topics,results,authors,index,signals):
    by_key={identity(it):it for it in authors}
    by_archive={identity(it):it for it in index["matches"]}
    notes=dict(ln.split(" ",1) for ln in (HERE/"focus.txt").read_text(encoding='utf8').splitlines() if ln)
    if set(by_key)-set(results):
        raise RuntimeError("Unverified author papers: "+str(set(by_key)-set(results)))
    rows=[]
    for key,it in results.items():
        y,l,t=key
        topic=topics[y,l]
        row={"id":id_of(it), **it, "contest":topic["contest"],"problem_title":topic["problem_title"],
            "topic_zh":topic["topic_zh"], "portal_url":topic["portal_url"],
            "title":"","local_path":"","pdf_url":"","author_url":"","archive_url":"","tags":[],
            "access":"official_index","features":None}
        if key in by_archive:
            row.update(by_archive[key])
            if row['archive_url']:
                row['access']='filename_index'
        if key in by_key:
            a=by_key[key]
            site="https://github.com/"+a["repo"]
            url=site+"/blob/"+a["commit"]+"/"+quote(a["file"],safe="/")
            path=file_for(a)
            local=path.exists() and not a.get('index_only')
            if local and hashlib.sha256(path.read_bytes()).hexdigest()!=a['sha256']:
                raise ValueError("Unexpected content: "+str(path))
            row.update(title=a["title"],pdf_url=url,author_url=site,focus=notes[t],
                local_path=path.relative_to(HERE.parent).as_posix() if local else "",
                features=signals.get(row["id"]),has_code=a["has_code"],has_tex=a["has_tex"],
                access="author_local" if local else "author_link",
                identity_note=a.get("identity","作者仓库 PDF 可见队号与官方赛果匹配。"))
        rows.append(row)
    order={"Outstanding Winner":0,"Finalist":1,"Meritorious Winner":2}
    return sorted(rows,key=lambda it:(-it["year"],it["problem"],order[it["award"]],it["team"]))

def build(args):
    authors=read("authors.json")
    if args.fetch_authors:
        fetch_authors(authors)
    if args.official:
        topics=official.official_topics(refresh=True)
        translate(topics)
        sources.gather(range(2000,args.until+1),refresh=True)
        results=official.collect_results(authors+read("extras.json"),args.until,refresh=True)
        official.check_counts(topics,results)
        if args.until>=2026 and len([k for k,v in results.items() if k[0]<=2026 and v['award']=='Outstanding Winner'])<629:
            raise ValueError("Official records incomplete, publication stopped.")
        save("data/results.json",list(results.values()))
        save("topics.json",list(topics.values()))
    else:
        topics={(it["year"],it["problem"]):it for it in read("topics.json")}
        results={identity(it):it for it in read("data/results.json")}
    if args.archives:
        index,reading=archives.create_index(results,topics,refresh=True)
        save("data/index.json",index)
        save("reading.json",reading)
    else:
        index=read("data/index.json")
        reading=read("reading.json")
    if args.analyze:
        signals=author_features(authors)
        save("data/features.json",signals)
    else:
        signals=read("data/features.json")
    rows=assemble(topics,results,authors,index,signals)
    save("catalog.json",rows)
    if (HERE/"page.html").exists():
        content=(HERE/"page.html").read_text(encoding="utf8")
        payload=json.dumps({"papers":rows,"topics":list(topics.values()),"reading":reading},
                           ensure_ascii=False,separators=(',',':')).replace("<",r"\u003c")
        (HERE/"index.html").write_text(content.replace("/*DATA*/null",payload),encoding="utf8")
    print("Verified",len(rows),dict(collections.Counter(it["award"] for it in rows)))
    print("Public author copies",sum(bool(it["local_path"]) for it in rows),
          "English analyzed",sum(bool(it["features"]) for it in rows))
    print("Third-party filename matches",sum(bool(it["archive_url"]) for it in rows))
    print("Problem entries",len(topics),"additional reading",len(reading))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official",action="store_true",help="Refresh official result PDFs and portal metadata")
    parser.add_argument("--until",type=int,default=2026,help="Last completed contest with published results")
    parser.add_argument("--archives",action="store_true",help="Refresh GitHub file-tree metadata, excluding PDFs")
    parser.add_argument("--analyze",action="store_true",help="Recompute structural signals using local PDFs")
    parser.add_argument("--fetch-authors",action="store_true",help="Restore missing pinned public author PDFs for personal study")
    build(parser.parse_args())

