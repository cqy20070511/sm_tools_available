"""Create a local sentence matrix once. Never sends paper text to a remote service."""
import json,sys,time,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import numpy as np
from app.vector import embed
def cached(items,name,kind='passage'):
    folder=root/'tmp';folder.mkdir(exist_ok=True)
    path=folder/(name+'.npz')
    digest=hashlib.sha256((kind+'\n'+'\n'.join(items)).encode()).hexdigest()
    res=None
    if path.exists():
        with np.load(path,allow_pickle=False) as data:
            if str(data['digest'])==digest:res=data['vectors'].copy()
    if res is None:res=np.zeros((len(items),384),dtype=np.float32)
    todo=sorted(np.where(~res.any(axis=1))[0],key=lambda i:len(items[i]))
    start=time.monotonic()
    for start_idx in range(0,len(todo),300):
        chunk=todo[start_idx:start_idx+300]
        res[chunk]=embed([items[i] for i in chunk],kind=kind,batch=22)
        np.savez(path,digest=digest,vectors=res)
        print(name,len(chunk)+start_idx,len(todo),round(time.monotonic()-start,1),flush=True)
    return res
if __name__=='__main__':
    path=root/'tmp/source_rows.json'
    if not path.exists():
        from writing.pair_source import build
        path.write_text(json.dumps(build(),ensure_ascii=False),'utf8')
    cached([r['en'] for r in json.loads(path.read_text('utf8'))['rows']],'raw_en')
