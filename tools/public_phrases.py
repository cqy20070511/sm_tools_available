"""Export reusable constructions and provenance without the source sentences."""
import json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'writing'
text=(root/'phrasebook.json').read_text('utf8')
d=json.loads(text)
d['publicEdition']=True
d['embeddingVersion']=hashlib.sha256(text.encode()).hexdigest()[:13]
kept=[];bits=0
for p in d['styles']+d['pairs']:
 for e in p.get('examples',[]):
  e['en']='原文请按队号与页码查阅'
 if p.get('kind')!='original':continue
 terms=[]
 for en,zh in p['bits']:
  if len(en.split())<=6 and len(en)<60 and en!=p['en']:
   kept.append(bits);terms.append([en,zh])
  bits+=1
 p['bits']=terms
 if 'frame' in p:
  f=p['frame']
  f['names']=['…']*len(f['names'])
  p['en'],p['zh']=f['en'],f['zh']
 else:
  p['en']=' · '.join(t[0] for t in terms) or 'See source'
  p['zh']=' · '.join(t[1] for t in terms) or '仅保留出处'
 p.pop('checked',None);p.pop('caution',None)
assert bits==d['bitCount']
d.update(bitCount=len(kept),checked=0,usageIndices=kept+list(range(bits,bits+d['frameCount'])))
(root/'phrasebook.public.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
print(len(kept),d['frameCount'])
