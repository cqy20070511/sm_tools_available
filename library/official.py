"""Data provenance for COMAP MCM/ICM problems and results, 1985 onward."""
import collections
import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import pymupdf

if __package__:
    from .sources import HERE, CACHE, PORTAL, MATRIX, RESULTS, public_get
else:
    from sources import HERE, CACHE, PORTAL, MATRIX, RESULTS, public_get

def clean(s):
    return " ".join(s.split())

def matching_key(s):
    return re.sub("[^a-z0-9]", "", s.lower())

def counted(s):
    num = re.search(r"\d+", s)
    return int(num[0]) if num else 0

def official_topics(refresh=False):
    matrix = public_get(MATRIX, CACHE/'matrix.html', refresh=refresh)
    portal = public_get(PORTAL, CACHE/'portal.html', refresh=refresh)
    study = collections.defaultdict(list)
    for row in BeautifulSoup(portal,"lxml").select("tr"):
        cells = [clean(t.get_text(" ",strip=True)) for t in row.find_all("td",recursive=False)]
        if len(cells)!=6 or cells[3] not in ("MCM","ICM") or not cells[0].isdigit():
            continue
        year, title, level, league, comment, papers = cells
        info = {"portal_url":urljoin(PORTAL,row.select_one("a")["href"]),
                "commentaries":counted(comment),"paper_count":counted(papers),"portal_title":title}
        study[int(year),league].append(info)
    tasks = {}
    for row in BeautifulSoup(matrix,"lxml").select("tr"):
        cells = [clean(t.get_text(" ",strip=True)) for t in row.find_all("td",recursive=False)]
        if len(cells)<5 or not cells[0].isdigit() or not cells[1].startswith("Problem"):
            continue
        year = int(cells[0])
        for league, topics in zip(["MCM", "ICM"], cells[1:3]):
            if topics.startswith("_"):
                continue
            if not topics.startswith("Problem") and league=="ICM":
                topics = "Problem C: " + topics
            pairs = re.findall(r"Problem ([A-FYZ]):\s*(.*?)(?= Problem [A-FYZ]:|$)", topics)
            available = study[year,league]
            for letter,title in pairs:
                entry = {"year":year, "contest":league, "problem":letter, "problem_title":title,
                         "portal_url":PORTAL,"commentaries":None,"paper_count":None}
                if available:
                    match = max(available, key=lambda opt: SequenceMatcher(None, matching_key(title),
                                    matching_key(opt['portal_title'])).ratio())
                    entry.update(match)
                    available.remove(match)
                    if matching_key(title)==matching_key(entry['portal_title']):
                        del entry['portal_title']
                tasks[year,letter] = entry
    for k,v in study.items():
        if v:
            print("Unresolved portal assignment",k,v)
    return tasks

def early_rows(year, name, page, text):
    """The printed reports before 2004 change layout with each year."""
    if name=="ICM2000Results.pdf":
        for row in text.split("Institution:")[1:]:
            team = re.search(r"Control #:\s+(\d+)", row)
            if team and "Outstanding Winner" in row:
                yield team[1],"C"
    elif name=="2001icmresultsreport.pdf" and page>1:
        for line in text.splitlines():
            team = re.search(r"\b(\d+)\b.*\bOutstanding",line)
            if team:
                yield team[1],"C"
    elif name=="ICM2002Results.pdf":
        for team in re.findall(r"Outstanding\s+(\d+)",text):
            yield team,"C"
    elif year==2003:
        if page==2:
            for team,letter in re.findall(r"^\s*(\d+).*\s([ABC])\s*$",text.split("Meritorious")[0],re.M):
                yield team,letter
    else:
        for line in text.splitlines():
            m = re.search(r"(\d+)\b.*?\s([AB])\s+Outstanding",line)
            if m:
                yield m[1],m[2]

def award_rows(name, url, target_ids=None):
    year = int(url.split("/results/")[0].split("/")[-1])
    dest = CACHE / "pdfs" / name
    if not dest.is_file():
        raise FileNotFoundError(dest)
    with pymupdf.open(dest) as document:
        scan = 0
        limit = len(document) if year<=2007 else min(len(document),9)
        wanted = set(target_ids or [])
        while scan < len(document) and (scan<limit or wanted):
            page = document[scan]
            scan += 1
            if year<=2003:
                for team,letter in early_rows(year,name,scan,page.get_text("text",sort=True)):
                    yield (year,letter,team,"Outstanding Winner",url,scan)
                continue
            if scan==1:
                continue
            # Several cells wrap at different line heights. Align with physical
            # PDF coordinates, not text order. Rotate into reading direction.
            ids, letters, awards = [], [], []
            rotate = page.rotation_matrix
            award_names = {"Outstanding":"Outstanding Winner","Finalist":"Finalist",
                           "Meritorious":"Meritorious Winner","Honorable":"Honorable Mention",
                           "Successful":"Successful Participant"}
            for token in page.get_text("words"):
                word = token[4]
                rect = pymupdf.Rect(*token[:4])*rotate
                x, y = rect.x0, rect.y0
                if x<35 and word.isdigit() and y>25:
                    ids.append((y,word))
                if x>475 and word in tuple("ABCDEFYZ"):
                    letters.append((y,word))
                if x>350 and word in award_names:
                    awards.append((y,award_names[word]))
            for base,team in ids:
                if not letters or not awards:
                    continue
                ly,letter = min(letters,key=lambda pair:abs(base-pair[0]))
                ay,award = min(awards,key=lambda pair:abs(base-pair[0]))
                if abs(base-ly)>8 or abs(base-ay)>(15 if year>=2007 else 7):
                    continue
                if not award.startswith("Outstanding") and team not in wanted:
                    continue
                wanted.discard(team)
                yield (year,letter,team,award,url,scan)

def official_results(targets=None, verbose=False):
    sources = json.loads((CACHE/"sources.json").read_text(encoding="utf8"))
    results={}
    for fname,url in sources.items():
        requests = targets.get(fname,set()) if targets else None
        for year,letter,team,award,source,page in award_rows(fname,url,requests):
            k = year, letter, team
            data = {"year":year,"problem":letter,"team":team,"award":award,
                    "source_url":source+"#page="+str(page),"verified":True}
            if k in results:
                if verbose:
                    print("Duplicate", k)
                continue
            results[k] = data
    return results

def check_counts(topics, results):
    counts=collections.Counter((y,l) for (y,l,t),it in results.items() if it["award"].startswith("Outstanding"))
    for key,it in topics.items():
        if key[0]>=2000 and counts[key] != it["paper_count"]:
            print(key, counts[key], 'O rows vs',it["paper_count"], 'official student papers')
        if 'portal_title' in it:
            print(key,it["problem_title"],"->",it["portal_title"])
    print("invalid result keys",counts.keys()-topics.keys())

def targets_by_file(entries):
    sources = json.loads((CACHE/"sources.json").read_text(encoding="utf8"))
    requests = collections.defaultdict(set)
    for it in entries:
        yr, letter = it["year"], it["problem"]
        matches = [key for key in sources if str(yr) in key and
                   (re.search("Problem[_ -]"+letter, key, re.I) or
                    (yr<=2007 and letter in 'AB' and 'MCM' in key.upper()) or
                    (yr<=2014 and letter=="C" and "ICM" in key))]
        if len(matches)!=1:
            raise RuntimeError((yr,letter,matches))
        requests[matches[0]].add(it["team"])
    return requests

def press_details(years,refresh=False):
    """Only years with control numbers on public award pages."""
    detail = {}
    for yr in years:
        url=RESULTS.format(year=yr)
        src=public_get(url,CACHE/f"{yr}.html",refresh=refresh)
        text=clean(BeautifulSoup(src,"lxml").get_text(" ",strip=True))
        text=text[text.lower().find("problem a results"):].split("Now Available")[0]
        blocks=re.split(r"Problem ([A-FYZ]) Results",text)
        for letter,segment in zip(blocks[1::2],blocks[2::2]):
            segment=re.sub(r"\s+20\d\d\s+(?:ICM|MCM)\s*$","",segment)
            group=re.split(r"\b(\d{7})\b",segment)
            for number,piece in zip(group[1::2],group[2::2]):
                clean_piece=piece.replace(" ,",",").replace("(Finalist)","").replace("Finalist —","")
                fields=[x.strip() for x in clean_piece.split("—")]
                detail[yr,letter,number] = {"institution":fields[0], "honor":" ".join(fields[1:]),
                    "announcement_url":url,"finalist":"finalist" in piece.lower()}
    return detail

def collect_results(entries, year_stop=2026, refresh=False):
    detail=press_details(range(2021,year_stop+1),refresh=refresh)
    targets=entries+[dict(year=y,problem=l,team=t) for y,l,t in detail]
    results=official_results(targets_by_file(targets))
    for key, it in detail.items():
        if key not in results:
            print("Announcement without matching result",key)
            continue
        if it.pop("finalist")!=(results[key]["award"]=="Finalist"):
            print("Conflicting designation",key)
        results[key].update(it)
    return results

if __name__=="__main__":
    topics=official_topics()
    print(len(topics),sum(t["paper_count"] or 0 for t in topics.values()),'papers')
    entries=json.loads((HERE/'authors.json').read_text(encoding='utf8'))
    results=official_results(targets_by_file(entries),verbose=True)
    for it in entries:
        key = it['year'], it['problem'], it['team']
        print("Owner",key,results.get(key,{}).get("award","missing"))
    print(len(results),'verified results')
    check_counts(topics,results)
    for key, obj in (("topics", topics), ("results",results)):
        (CACHE/(key+".json")).write_text(json.dumps(list(obj.values()),ensure_ascii=False,indent=2),encoding="utf-8")

