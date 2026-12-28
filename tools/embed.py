"""Cache historical problem and algorithm embeddings. No network calls."""
import json,time,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.vector import *
from app.reading import training_text
def build():
    corpus=ROOT/'corpus'
    out=corpus/'vectors.npz'
    cdir=ROOT/'tmp/vectors';cdir.mkdir(exist_ok=True,parents=True)
    problems=json.loads((corpus/'problems.json').read_text('utf8'))
    data={}
    start=time.monotonic()
    for i,p in enumerate(problems):
        text=training_text((corpus/'text'/f"{p['id']}.txt").read_text('utf8'))
        cache=cdir/(hashlib.sha256(text.encode()).hexdigest()+'.npy')
        if cache.exists():v=np.load(cache,allow_pickle=False)
        else:
            v=multi_embed(text)
            np.save(cache,v)
        data[p['id']]=v
        if i%10==0:print(i,round(time.monotonic()-start,1),flush=True)
    methods=json.loads((ROOT/'methods/catalog.json').read_text('utf-8-sig'))
    for m in methods:
        s=' '.join([m['title'],m['plain'],m['inputs'],m['example'],' '.join(m['keywords'])])
        data['method_'+m['id']]=embed([s])[0]
    np.savez_compressed(out,**data)
    print(len(data),round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':build()
