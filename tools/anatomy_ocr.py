"""Optional offline recovery of headings from scanned pages, after build_anatomy.py --cache-only.
Uses the local layout cache and the same optional recognition files as paper_scan.py.
"""
import os, re
os.environ['OPENBLAS_NUM_THREADS']='1'
from build_anatomy import LIB, CACHE, read, load_cache, file_for, compact, ProcessPoolExecutor
import gzip

OCR=CACHE/'ocr'


def start():
    global scan
    import paper_scan as scan
    scan.start()


def recover(p):
    out=OCR/(p['id']+'.gz')
    if not file_for(p).is_file() or out.exists():return
    raw=load_cache(p)
    if sum(len(lines)>10 for lines in raw)>=len(raw)*.5 and sum(
        len(re.findall('[a-zA-Z]{3,}|[一-鿿]', ' '.join(q[-1] for q in lines)))>=20 for lines in raw
    )>=len(raw)*.4:return
    boxes=read(LIB/'tmp/atlas/scan'/(p['id']+'.json'))
    doc=scan.pdf.open(file_for(p))
    rows={}
    for n,bb in enumerate(boxes):
        candidates=[]
        w,h=bb['size']
        for k,conf,x,y,u,v in bb['blocks']:
            if k!=0 or conf<.37 or (v-y)>h*.042 or (u-x)<w*.09:continue
            if any(abs(y-c[1])<8 for c in candidates):continue
            candidates.append((x,y,u,v))
        if not candidates:continue
        im=scan.raster(doc[n])
        heads=[]
        for x,y,u,v in candidates:
            label=scan.recognize(im.crop((max(0,x-5),max(0,y-3),min(w,u+5),min(h,v+3))))
            if len(label)>3:heads.append([round(y/h*1000),round(v/h*1000),14,1,label])
        if heads:rows[n]=heads
    out.write_bytes(gzip.compress(compact(rows).encode(),mtime=0))
    print(p['id'],len(rows),flush=True)


if __name__=='__main__':
    OCR.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(5,initializer=start) as ex:
        list(ex.map(recover,read(LIB/'catalog.json')))
