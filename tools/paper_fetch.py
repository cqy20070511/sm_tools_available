"""Prepare a private cache for local figure reading, without changing the catalogue."""
from pathlib import Path
import json,concurrent.futures as cf,urllib.parse,requests,time,sys
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'library/tmp/atlas'
D.mkdir(exist_ok=True,parents=True)
cat=json.loads((ROOT/'library/catalog.json').read_text('utf8'))
def fetch(r):
 dest=D/(r['id']+'.pdf')
 if dest.exists():return
 url=r['archive_url'].replace('github.com/','raw.githubusercontent.com/').replace('/blob/','/')
 if not url.startswith('https://raw.githubusercontent.com/'):return
 for attempt in range(3):
  try:
   with requests.get(url,timeout=(12,55),stream=True) as res:
    res.raise_for_status()
    with dest.with_suffix('.part').open('wb') as out:
     for chunk in res.iter_content(131072):out.write(chunk)
    with dest.with_suffix('.part').open('rb') as f:
     assert b'%PDF-' in f.read(1024)
    dest.with_suffix('.part').replace(dest)
   print(r['id'],dest.stat().st_size,flush=True);return
  except Exception as e:
   if attempt==2:print('ERROR',r['id'],str(e)[:140],flush=True)
   else:time.sleep(2**attempt)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(8) as ex:list(ex.map(fetch, [r for r in cat if r['access']=='filename_index']))
