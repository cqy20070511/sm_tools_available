"""Rebuild the local COMAP study archive using public, non-authenticated links."""
import concurrent.futures as cf
import hashlib, json, re, sys, time, threading
from pathlib import Path
from urllib.parse import urljoin,unquote, urlparse
import requests
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
BASE="https://www.contest.comap.com/undergraduate/contests/"
MATRIX=BASE+"matrix/index.html"
RAW=ROOT/"corpus/raw"
RAW.mkdir(parents=True,exist_ok=True)
cache={}
sessions=threading.local()

def get(pair):
    dest,url=pair
    if not getattr(sessions,"s",None):
        sessions.s=requests.Session()
        sessions.s.headers['User-Agent']='MCMResearchStudy/1.0 (local educational archive)'
    p=RAW/dest
    info=dict(file=dest,source=url)
    try:
        if not p.exists() or (p.stat().st_size<1024 and p.read_bytes().startswith(b'version https://git-lfs')):
            time.sleep(.6)
            r=sessions.s.get(url,timeout=(9,35))
            r.raise_for_status()
            if urlparse(r.url).hostname not in {"www.contest.comap.com","contest.comap.com","raw.githubusercontent.com"}:
                raise ValueError("external redirect")
            if r.content.startswith(b'version https://git-lfs') and url.startswith('https://raw.githubusercontent.com/'):
                expected=re.search(rb'sha256:([0-9a-f]{64})',r.content)[1].decode()
                u=url.replace('raw.githubusercontent.com/', 'media.githubusercontent.com/media/',1)
                r=sessions.s.get(u,timeout=(12,60))
                r.raise_for_status()
                if hashlib.sha256(r.content).hexdigest()!=expected: raise ValueError("LFS content mismatch")
                info['media']=u
            valid={'.pdf':b'%PDF-', '.xlsx':b'PK', '.zip':b'PK', '.xls':b'\xd0\xcf'}
            if p.suffix in valid and not r.content.startswith(valid[p.suffix]): raise ValueError("unexpected type")
            if p.suffix=='.csv' and b'<html' in r.content.lower()[:1000]:raise ValueError('HTML, not data')
            p.write_bytes(r.content)
        info.update(size=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    except Exception as e:
        info.update(error=str(e))
    print(dest,info.get("size",info.get("error")),flush=True)
    cache[dest]=info
    return info

def parse(name):return BeautifulSoup((RAW/name).read_bytes(),'lxml')
def batch(tasks):
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(get,tasks.items()))
def home(y):return BASE+f'mcm/contests/{y}/problems/'
def main():
    batch({'matrix.html':MATRIX,**{f'{y}.html':home(y) for y in range(1999,2027)}})
    links={}
    rows={}
    for tr in parse("matrix.html").select("tr"):
        cells=tr.find_all('td',recursive=False)
        if len(cells)<3:continue
        yr=cells[0].get_text(strip=True)
        if not re.fullmatch(r'(?:19|20)\d\d',yr):continue
        y=int(yr)
        rec=[]
        for cell in cells[1:3]:
            rec.append({'text':' '.join(cell.get_text(" ",strip=True).split()),'links':[]})
            for a in cell.select('a[href]'):
                url=urljoin(MATRIX,a['href'])
                title=' '.join(a.get_text(" ",strip=True).split())
                rec[-1]['links'].append([title,url])
                if y<=1999 and url.lower().endswith((".pdf",".htm")) and "highschool" not in url:
                    links[url.rsplit("/",1)[-1]]=url
                if y>=1999 and url.startswith(home(y)) and url.lower().endswith(('.pdf','.zip','.php','.htm','.html')):
                    links[str(y)+'_'+unquote(url.rsplit('/',1)[-1])]=url
        rows[y]=rec
    (RAW/'matrix.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    for y in range(1999,2027):
        if not (RAW/f'{y}.html').exists():continue
        for a in parse(f'{y}.html').select('a[href]'):
            url=urljoin(home(y),a['href'].strip())
            if url.startswith(home(y)) and url.lower().endswith(('.pdf','.csv','.zip','.xlsx','.xls','.htm','.html','.php')) and not 'index.' in url:
                name=unquote(url.rsplit('/',1)[-1])
                if re.fullmatch(r'[\w .()\-]+',name):
                    links[str(y)+'_'+name]=url
        if y in (2021,2022,2024):
            # Published annual PDF format, e.g. 2024_MCM_Problem_C.pdf.
            for c in 'ABCDEF':
                f=f"{y}_{'MCM' if c in 'ABC' else 'ICM'}_Problem_{c}.pdf"
                links[f'{y}_{f}']=home(y)+f
    links.update(json.loads((ROOT/'corpus/public_sources.json').read_text(encoding='utf-8')))
    batch(links)
    (ROOT/'corpus/downloads.json').write_text(json.dumps(sorted(cache.values(),key=lambda x:x['file']),indent=2,ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':main()
