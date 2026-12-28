from paper_curate import *
def splittable():
 jobs=[];seen=set()
 for f in sorted(BOX.glob('*.json')):
  doc=None
  for pg,page in enumerate(json.loads(f.read_text('utf8')),1):
   w,h=page['size']
   for fig in page['figs']:
    b=fig['b'];x,y,u,v=b[2:]
    if u-x<.45*w:continue
    caps={}
    for c in sorted(page['captions'],key=lambda c:c[1],reverse=True):
     m=re.match(r'(?i)^(?:fig(?:ure)?|igure|gure)[.: ]*(\d{1,3})(?:[.: ]|$)',c[-1])
     if m and -40<c[3]-v<94 and x<(c[2]+c[4])/2<u:caps.setdefault(m[1],c)
    if len(caps) not in [2,3]:continue
    caps=sorted(caps.items(),key=lambda z:z[1][2])
    if max(c[3] for n,c in caps)-min(c[3] for n,c in caps)>39:continue
    if any(a[1][4]>z[1][2]+15 for a,z in zip(caps,caps[1:])):continue
    if doc is None:
     path=D/(f.stem+'.pdf')
     if not path.exists():path=ROOT/'library/output/pdf'/(f.stem+'.pdf')
     doc=pdf.open(path)
    im=raster(doc[pg-1]);v=min(v,min(c[3] for n,c in caps)-1)
    pts=[x]
    for (n,c),(m,d) in zip(caps,caps[1:]):
     mid=(c[4]+d[2])//2
     l=max(x,mid-58);r=min(u,mid+58)
     area=np.asarray(im.crop((l,y,r,v)).convert('L'))
     ink=(area<211).sum(0)
     pts.append(int(l+np.argmin(ink+abs(np.arange(l,r)-mid)*.09)))
    pts.append(u)
    for j,(n,c) in enumerate(caps):
     if (f.stem,pg,n) in seen:continue
     seen.add((f.stem,pg,n));l,r=pts[j:j+2]
     if r-l<126:continue
     ni=f'{f.stem}-{pg:03}-s{n}'
     im.crop((l,y,r,v)).save(IMG/(ni+'.png'),compress_level=1)
     jobs.append(dict(file=ni,title=c[-1],b=[18,b[1],l,y,r,v],page=pg,id=f.stem,num=n,traits=style(ni),rank=3.15,parent=fig['file'],reason=''))
 return jobs
if __name__=='__main__':
 j=splittable()
 print(len(j),flush=True)
 if j:
  vec=embed([IMG/(r['file']+'.png') for r in j],model('vision_model_quantized.onnx',4))
  score(vec,train(),j)
 (D/'splits.json').write_text(json.dumps(j,ensure_ascii=False),'utf8')
