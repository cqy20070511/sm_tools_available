"""Index each observed phrase and transferable frame independently of the curated bank."""
import sys,json,hashlib,re
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from tools.embed_phrases import cached
w=root/'writing'
def run():
    txt=(w/'phrasebook.json').read_text('utf8')
    rows=[r for r in json.loads(txt)['pairs'] if r['kind']=='original']
    entries=[(en,zh) for p in rows for en,zh in p['bits']]+[(p['frame']['en'],p['frame']['zh']) for p in rows if p.get('frame')]
    data={}
    for n,items,kind in [('en',[s.lower() for s,z in entries],'passage'),('zh',[z for s,z in entries],'query')]:
        unique=list(dict.fromkeys(items))
        offset={s:i for i,s in enumerate(unique)}
        data[n]=cached(unique,'usage_'+n,kind).astype('float16')
        data[n+'id']=np.array([offset[s] for s in items],dtype=np.int32)
    np.savez_compressed(w/'usage_model.npz',version=hashlib.sha256(txt.encode()).hexdigest()[:13],**data)
if __name__=='__main__':run()
