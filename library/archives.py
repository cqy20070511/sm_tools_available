"""Cross-reference public filenames only; do not collect files from third-party bundles."""
import collections
import re
from urllib.parse import quote
if __package__:
    from .sources import git_tree
else:
    from sources import git_tree

ARCHIVES=[
    "Jackksonns/MCM-ICM-Outstanding-Papers",
    "Zhangxzhang20/MCM-ICM2025",
    "haiziyao/MCMICM",
    "dick20/MCM-ICM",
    "Chen-Jin-Han/Math-Modeling",
]

def filename_url(tree,path):
    return f"https://github.com/{tree['repo']}/blob/{tree['commit']}/{quote(path)}"

def archive_entries(tree, results):
    """Only place team IDs already confirmed in the official results in the main index."""
    matches=[]
    by_team=collections.defaultdict(list)
    for key in results:
        by_team[key[2]].append(key)
    for path in tree['files']:
        tagged=path.startswith("20个最常用模型整理的美赛论文/")
        if tree['repo'].startswith("Chen-") and "美赛特等奖论文/" not in path and not tagged:
            continue
        if any(marker in path for marker in ("恢复权限","无水印","2013年前所有","Successful","Honorable")):
            continue
        fn=path.rsplit("/",1)[-1]
        num=re.search(r"(?<!\d)(\d{5,7})(?!\d)",fn)
        classic=re.fullmatch(r"([A-FYZ])-(\d+)-\s*(?:Outstanding|Finalist|Meritorious)\.pdf",fn,re.I)
        if not num and not classic:
            continue
        team=classic[2] if classic else num[1]
        candidates=by_team[team]
        if classic:
            candidates=[k for k in candidates if path.startswith(str(k[0])) and k[1]==classic[1]]
        if len(candidates)!=1:
            continue
        y,l,t=candidates[0]
        if not tagged:
            years=re.findall(r"20[012]\d",path.rsplit('/',1)[0])
            if years and int(years[-1])!=y:
                # E.g. numerous folders marked 2013 contain 2012 results.
                continue
            letter=re.search(r"/([A-FYZ])(?:/|题)",path)
            if letter and letter[1]!=l:
                continue
        item={"year":y,"problem":l,"team":t,"repo":tree['repo'],"path":path}
        if tagged:
            item["tag"]=" ".join(path.split("/")[1].strip().split())
        title=re.fullmatch(r"([A-F])(\d{5})-(.+)\.pdf",fn,re.I)
        if title and y==2018:
            item["filename_title"]=title[3].strip()
        matches.append(item)
    return matches

def historical(tree,topics):
    """Title leads without a control number stay separate from verified winners."""
    found={}
    for p in tree["files"]:
        match=re.search(r"/2013年前所有的论文/(\d{4})([ab]?)/(.+)",p)
        if not match:
            continue
        yr,letter,name=int(match[1]),match[2].upper(),match[3].split("/")[-1]
        if not letter or name.startswith("abbr_") or "中文" in name or re.search(r"^mcm|^\d{4}MCM",name,re.I):
            continue
        if re.search(r"[\u4e00-\u9fff]",name) or name.lower() in ("s model.pdf","crime.pdf"):
            continue
        if yr in range(1991,1995):
            letter={"A":"B","B":"A"}[letter]
        if "C题/" in p:
            letter="C"
        if yr==1996 and "helix" in name.lower():
            continue
        text=re.sub(r"(?i)(?:\s*\.pdf)+$","",name).replace("_"," ").strip().strip(".")
        marked=re.match(r"^(?:19|20)\d{2} [ABC] ([OMHJPC])\b",text)
        label=marked[1] if marked else ""
        comment=label in ("J","C","P") or re.search(r"commentary|editorial|judge\b",text,re.I)
        text=re.sub(r"^(?:19|20)\d{2} [ABC] (?:[OMHJPC] (?:[ZP] )?)?","",text)
        text=re.sub(r"^(?:201[01]|89 |s (?=commentary|editorial))","",text,flags=re.I)
        text=re.sub(r"\s*(?:\(\d\)|\(FFA\)|1)$","",text)
        text=" ".join(text.split()).strip(" .")
        if len(text)<8 or not (yr,letter) in topics:
            continue
        kind="点评线索" if comment else "历史题名"
        key=(yr,letter,kind,re.sub("[^a-z0-9]","",text.lower().replace("judge’s commentary","")))
        if key in found:
            continue
        it=topics[yr,letter]
        found[key]=dict(year=yr,problem=letter,kind=kind,title=text,topic_zh=it["topic_zh"],
            source_url=filename_url(tree,p),portal_url=it["portal_url"],
            note="文件名索引，未核实正文和奖项。"+("原目录 A、B 对调，按官方题意归类。" if 1991<=yr<=1994 else ""))
    return list(found.values())

def create_index(results,topics,refresh=False):
    pointers,versions,reading={}, {}, []
    for repo in ARCHIVES:
        tree=git_tree(repo,refresh=refresh)
        versions[repo]=tree["commit"]
        for it in archive_entries(tree,results):
            key=(it["year"],it["problem"],it["team"])
            found=pointers.setdefault(key,{"year":key[0],"problem":key[1],"team":key[2],"tags":[]})
            if it.get("tag"):
                if it["tag"] not in found["tags"]:
                    found["tags"].append(it["tag"])
                    found["tag_source"]="https://github.com/"+repo+"/tree/"+tree["commit"]+"/"+quote(it["path"].split("/")[0])
                continue
            if not found.get('archive_url'):
                found['archive_url']=filename_url(tree,it["path"])
            if it.get("filename_title"):
                found["filename_title"]=it["filename_title"]
        if repo.startswith("Chen-"):
            reading.extend(historical(tree,topics))
        elif repo.startswith("Zhang"):
            for name in tree["files"]:
                m=re.search(r"2009_MCM_Judges_Commentary_Problem_([AB])\.pdf$",name)
                if m:
                    topic=topics[2009,m[1]]
                    reading.append(dict(year=2009,problem=m[1],kind="点评线索",title="MCM Judges’ Commentary",
                        topic_zh=topic["topic_zh"],source_url=filename_url(tree,name),portal_url=topic["portal_url"],
                        note="第三方文件名索引。原文请优先查看官方学术资源。"))
    for yr in range(2002,2013):
        reading.append(dict(year=yr,problem="",kind="高校目录",title=f"University of Wisconsin–Madison · {yr} MCM Solutions",
            topic_zh="年度合辑",source_url=f"https://people.math.wisc.edu/~spagnolie/COMAP/solns/{yr}mcmsolutions.pdf",
            portal_url="https://people.math.wisc.edu/~spagnolie/COMAP/",note="高校备赛网站的往届资料入口，可能包含期刊编辑版，非标准提交模板。"))
    return {"repositories":versions,"matches":list(pointers.values())},reading

