"""Private, local-only detection of figures in MCM papers. Coordinates always refer to PDF page order."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from paper_fetch import ROOT,D,cat
from pathlib import Path
import time,sys,json,re,concurrent.futures as cf
import numpy as np,pymupdf as pdf,onnxruntime as ort
from PIL import Image
pdf.TOOLS.mupdf_display_errors(False)
pdf.TOOLS.mupdf_display_warnings(False)
M=ROOT/'tmp/mt/clip'
BOX=D/'scan';IMG=D/'crops'
for d in [BOX,IMG]:d.mkdir(exist_ok=True)
def model(name,threads=1):
 opt=ort.SessionOptions();opt.intra_op_num_threads=threads;opt.inter_op_num_threads=1;opt.log_severity_level=3
 return ort.InferenceSession(str(M/name),opt,providers=['CPUExecutionProvider'])
def start():
 global layout,ocr,chars
 layout=model('pp_doclayout_s.onnx');ocr=model('model.onnx')
 chars=['']+(M/'en_dict.txt').read_text('utf8').splitlines()+[' ']
def recognize(im):
 w,h=im.size
 im=im.resize((min(1480,max(48,round(48*w/h))),48),Image.Resampling.BILINEAR)
 x=np.asarray(im,np.float32)[:,:,::-1]/127.5-1
 y=ocr.run(None,{'x':x.transpose(2,0,1)[None]})[0][0]
 idx=y.argmax(1)
 return ''.join(chars[v] for i,v in enumerate(idx) if v and (not i or idx[i-1]!=v)).strip()
def detect(im):
 w,h=im.size
 x=np.asarray(im.resize((480,480),Image.Resampling.BILINEAR),np.float32)/255
 x=((x-[.485,.456,.406])/[.229,.224,.225]).astype('f')
 pred=layout.run(None,{'image':x.transpose(2,0,1)[None],'scale_factor':np.array([[480/h,480/w]],'f')})[0]
 return sorted([(int(k),round(float(p),3),max(0,int(x)),max(0,int(y)),min(w,int(u)),min(h,int(v))) for k,p,x,y,u,v in pred if p>=.245 and min(w,u)-max(x,0)>8 and min(h,v)-max(y,0)>5],key=lambda b:b[3])
def area(b):return (b[4]-b[2])*(b[5]-b[3])
def overlap(a,b):return max(0,min(a[4],b[4])-max(a[2],b[2]))*max(0,min(a[5],b[5])-max(a[3],b[3]))
def raster(page):
 s=min(1180/page.rect.width,1720/page.rect.height)
 pix=page.get_pixmap(matrix=pdf.Matrix(s,s),alpha=False,annots=False)
 return Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
def scan(path):
 name=path.stem;report=BOX/(name+'.json')
 if report.exists():return
 try:
  doc=pdf.open(path)
  pages=[]
  for page in doc:
   im=raster(page);w,h=im.size
   blocks=detect(im);text=page.get_text().strip()
   pics=[];caps=[]
   for b in blocks:
    k,prob,x,y,u,v=b
    if k in (6,17,9) and prob>=.26 and not any(overlap(c,b)>.75*min(area(c),area(b)) for c in caps):
     title=page.get_text(clip=pdf.Rect(x-3,y-2,u+3,v+2)* (page.rect.width/w)).strip() if text else ''
     if not title or len(title)>400:
      size=min(v-y,round(w*.027))
      title=recognize(im.crop((max(0,x-3),max(0,y-2),min(w,u+3),min(h,y+size+2))))
     caps.append([*b,' '.join(title.split())[:210]])
    if k in (1,18) and u-x>w*.09 and v-y>h*.033 and area(b)>w*h*.005 and area(b)<w*h*.91:pics.append(b)
   for c in caps:
    if not re.match(r'(?i)^(?:fig|igure|gure)',c[-1]):continue
    if not any(-22<c[3]-p[5]<85 and min(c[4],p[4])-max(c[2],p[2])>0 for p in pics):
     for b in blocks:
      if b[0] in (8,7,14,2) and b[5]<=c[3]+6 and b[5]>c[3]-60 and area(b)>w*h*.02 and overlap(b,c)<.1*area(c) and b[4]>c[2] and c[4]>b[2]:
       pics.append(b);break
   # Include uncaptained embedded graphics missed by the layout detector.
   for info in (page.get_image_info() if text else []):
    x,y,u,v=[int(t*w/page.rect.width) for t in info['bbox']]
    b=(99,.4,max(x,0),max(y,0),min(u,w),min(v,h))
    if b[4]>b[2] and b[5]>b[3] and .023*w*h<area(b)<.62*w*h and u-x>w*.18 and v-y>h*.065 and not any(overlap(b,a)>.45*min(area(a),area(b)) for a in pics):pics.append(b)
   figs=[]
   for b in sorted(pics,key=area,reverse=True):
    if any(overlap(b,a['b'])>.8*min(area(a['b']),area(b)) for a in figs):continue
    k,prob,x,y,u,v=b
    matches=[]
    for c in caps:
     if c[0]==9 and 'fig' not in c[-1].lower():continue
     if min(c[4],u)-max(c[2],x)<0:continue
     gap=c[3]-v
     score=(0 if re.match(r'(?i)^(?:fig|igure|gure)',c[-1]) else 45)+abs(gap)+.055*abs(x+u-c[2]-c[4])
     if -24<gap<max(93,h*.075):matches.append((score,c[-1]))
     elif 0<=y-c[5]<52:matches.append((y-c[5]+62,c[-1]))
    title=min(matches)[1] if matches else ''
    fname=f'{name}-{page.number+1:03}-{len(figs)+1}'
    crop=im.crop((max(0,x-7),max(0,y-6),min(w,u+7),min(h,v+6)))
    crop.save(IMG/(fname+'.png'),compress_level=1)
    figs.append(dict(file=fname,b=b,title=title))
   pages.append(dict(size=[w,h],captions=caps,figs=figs,blocks=blocks))
  report.with_suffix('.part').write_text(json.dumps(pages,ensure_ascii=False),'utf8');report.with_suffix('.part').replace(report)
  print(name,len(pages),sum(len(i['figs']) for i in pages),flush=True)
 except Exception as ex:print('ERROR',name,str(ex)[:200],flush=True)
if __name__=='__main__':
 if 'test' in sys.argv:
  start()
  for f in [next(D.glob('*.pdf')),ROOT/'library/output/pdf/2025-E-2508861.pdf']:scan(f)
 else:
  with cf.ProcessPoolExecutor(6,initializer=start) as pool:
   seen=set()
   while True:
    todo=[p for p in [*(ROOT/'library/output/pdf').glob('*.pdf'),*D.glob('*.pdf')] if p not in seen and not (BOX/(p.stem+'.json')).exists()]
    if todo:
     seen.update(todo);list(pool.map(scan,todo))
    elif (D/'finished').exists() or len(seen)>=516:break
    else:time.sleep(5)
