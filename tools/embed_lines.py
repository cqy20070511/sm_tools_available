"""Cache source-line features for training a sentence-level classifier."""
from pathlib import Path
import sys,hashlib,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.reading import analyze_lines
from app.ranking import cases,read_case,CORPUS
from app.vector import embed,np
def run():
    out={}
    start=time.monotonic()
    for p in cases():
        if p['year']<2016:continue
        key=p['id']; rows=analyze_lines(read_case(key))
        s=[r['text'] for r in rows]
        # Use individual rows for deterministic outputs without batch quantization effects.
        out[key]=embed(s)
        out[key+'_sha']=np.array(hashlib.sha256('\n'.join(s).encode()).hexdigest())
        print(key,len(s),round(time.monotonic()-start,2),flush=True)
    np.savez_compressed(CORPUS/'lines.npz',**out)
if __name__=='__main__':run()
