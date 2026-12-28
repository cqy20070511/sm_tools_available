"""Second pass for missed captions, including the link-only source."""
from paper_vectors import *
import requests
R=D/'additional';R.mkdir(exist_ok=True)
def review(f):
 rows=json.loads(f.read_text('utf8'));extras=[]
 doc=None
 for page,p in enumerate(rows):
  w,h=p['size'];im=None
  for c in p['captions']:
   if not re.match(r'(?i)^(fig|igure|gure)',c[-1]) or c[3]<.16*h:continue
   if any(-45<c[3]-b[5]<115 and min(c[4],b[4])>max(c[2],b[2]) for b in [i['b'] for i in p['figs']]+[i['b'] for i in extras if i['page']==page+1]):continue
   x=int(.074*w);u=w-x;v=c[3]-4
   peers=[a for a in p['captions'] if abs(a[3]-c[3])<30 and (c[4]<a[2] or a[4]<c[2])]
   if peers:
    if c[2]<peers[0][2]:u=w//2
    else:x=w//2
   y=max([int(.075*h)]+[b[5] for b in p['blocks'] if b[0] in (2,0,6,17,9,7,13,15) and b[1]>.49 and b[5]<v-40 and b[2]<u-12 and b[4]>x+12])
   if v-y<75:continue
   if doc is None:
    path=D/(f.stem+'.pdf')
    if not path.exists():path=ROOT/'library/output/pdf'/(f.stem+'.pdf')
    doc=pdf.open(path)
   if im is None:im=raster(doc[page])
   crop=im.crop((x,y,u,v))
   fname=f'{f.stem}-{page+1:03}-r{len(extras)+1}'
   crop.save(IMG/(fname+'.png'),compress_level=1)
   extras.append(dict(file=fname,b=[98,.31,x,y,u,v],title=c[-1],page=page+1))
 if extras:np.save(R/(f.stem+'.npy'),embed([IMG/(a['file']+'.png') for a in extras],net))
 (R/f.name).write_text(json.dumps(extras,ensure_ascii=False),'utf8')
def linkonly():
 import paper_scan as ps
 ps.start()
 item=next(r for r in cat if r['access']=='author_link')
 url=item['pdf_url'].replace('github.com/','raw.githubusercontent.com/').replace('/blob/','/')
 r=requests.get(url,timeout=90);r.raise_for_status()
 doc=pdf.open(stream=r.content,filetype='pdf')
 rows=[]
 for page in doc:
  im=raster(page);w,h=im.size
  blocks=ps.detect(im);seen=[]
  for b in sorted(blocks,key=area,reverse=True):
   k,prob,x,y,u,v=b
   if k not in [1,18] or v-y<62 or area(b)<.008*w*h or any(overlap(b,z)>.7*area(b) for z in seen):continue
   seen.append(b);crop=im.crop((x,y,u,v))
   result=net.run(None,{'pixel_values':prep(crop)[None]})[0]
   title=min([(abs(c[3]-v),ps.recognize(im.crop((c[2],c[3],c[4],min(c[5],c[3]+31))))) for c in blocks if c[0] in [6,17] and -20<c[3]-v<90 and c[4]>x and c[2]<u],default=(0,''))[1]
   rows.append(dict(page=page.number+1,file=f"{item['id']}-{page.number+1:03}-{len(seen)}",b=b,title=title,vector=normal(result)[0].tolist(),size=list(crop.size)))
 (D/'link.json').write_text(json.dumps(dict(pages=len(doc),rows=rows)),'utf8')
if __name__=='__main__':
 net=model('vision_model_quantized.onnx')
 if not (D/'link.json').exists():
  try:linkonly()
  except Exception as e:print('LINK ERROR',e)
 while True:
  todo=[f for f in BOX.glob('*.json') if not (R/f.name).exists()]
  for f in todo:
   try:review(f)
   except Exception as e:print('ERROR',f.stem,e)
  print(len(list(R.glob('*.json'))),flush=True)
  if not todo:
   if (D/'analyzed').exists():break
   time.sleep(6)
