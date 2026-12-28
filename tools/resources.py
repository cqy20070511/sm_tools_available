"""Build a local source index and verify accessible link responses without running third-party code."""
import csv,json,re,sys,time,concurrent.futures as cf
from pathlib import Path
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
def entries():
    with (ROOT/'docs/resources.tsv').open(encoding='utf-8-sig') as f:
        for i,r in enumerate(csv.reader(f,delimiter='\t')):
            if i==0:continue
            if len(r)!=7:raise ValueError((i,r))
            yield dict(id=f'L{i:03}',group=r[0],title=r[1],purpose=r[2],types=r[3],tags=r[4].split(),url=r[5],note=r[6])
def probe(item):
    try:
        with requests.get(item['url'],stream=True,timeout=(7,14),headers={'User-Agent':'MCM-prep-link-check/1.0 (individual educational study)'}) as r:
            item['status']=r.status_code
            if 'html' in r.headers.get('Content-Type',''):
                doc=BeautifulSoup(next(r.iter_content(130000),b''),'lxml')
                item['site_title']=doc.title.get_text(strip=True)[:140] if doc.title else ''
            if item['status']>=400:print(item['id'],item['title'],r.status_code,flush=True)
    except Exception as e:
        item['status']=None;print(item['id'],item['title'],type(e).__name__,flush=True)
    item['checked']=time.strftime('%Y-%m-%d')
    return item
def main():
    rows=list(entries())
    assert len({x['url'] for x in rows})==len(rows)
    with cf.ThreadPoolExecutor(4) as pool:checked=list(pool.map(probe,rows))
    (ROOT/'docs/resources.json').write_text(json.dumps(checked,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(rows),sum(x.get('status')==200 for x in checked))
if __name__=='__main__':main()
