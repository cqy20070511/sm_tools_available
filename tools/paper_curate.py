"""Index the private MCM collection. Outputs stay outside dist and source packages."""
from paper_vectors import *
import hashlib,shutil,collections,csv,io
from scipy.ndimage import label,find_objects
from sklearn.svm import SVC
ROOTOUT=ROOT/'library/output/figure-study'
R=D/'additional'
for d in [ROOTOUT,ROOTOUT/'thumb',ROOTOUT/'figures',D/'traits']:d.mkdir(parents=True,exist_ok=True)
categories=[s.split('\t') for s in (ROOT/'tools/paper_types.tsv').read_text('utf8').splitlines()]
keys=[x[0] for x in categories];meta={x[0]:x for x in categories}
keymap=dict(zip('lasbjvhucgm nw dzipkyr oftex'.replace(' ',''),['line','band','scatter','bar','hist','box','heatmap','surface','contour','geo','route','network','flow','mechanism','geometry','pie','panel','radar','timeline','tree','other','photo','table','text','junk']))
keys.append('junk')
def style(file):
 fname=IMG/(file+'.png')
 with Image.open(fname) as im:
  w,h=im.size
  thumb=im.convert('RGB');thumb.thumbnail((415,285))
  thumb.save(ROOTOUT/'thumb'/(file+'.jpg'),quality=84)
  thumb.thumbnail((230,175));px=np.asarray(thumb,dtype='int16')
 H,W=px.shape[:2]
 lo=px.min(2);sat=px.max(2)-lo
 dark=(lo<203);color=(sat>32)&(lo<217)
 # Robust sampled colors, excluding paper white and very light antialiasing.
 palette=[]
 if color.mean()>.004:
  vals=px[color]
  ar=[int(x) for x in ((vals//32)*[64,8,1]).sum(1)]
  ar=np.asarray(ar)
  for k,n in collections.Counter(ar).most_common(25):
   if n<.024*len(ar):break
   rgb=np.median(vals[ar==k],axis=0)
   if all(np.linalg.norm(rgb-u)>68 for u in palette):palette.append(rgb)
   if len(palette)>=4:break
 if not palette:palette=[np.array([46,51,56]),np.array([150,156,161])]
 hexes=['#%02X%02X%02X'%tuple(c.astype(int)) for c in palette]
 def gaps(profile):
  cut=np.where(np.diff(np.r_[False,profile,False]))[0].reshape(-1,2)
  return [round((u+v)*50/len(profile)) for u,v in cut if .14*len(profile)<u<v<.86*len(profile) and (v-u)>=max(3,.025*len(profile))]
 cols=gaps(dark.mean(0)<.012);rows=gaps(dark.mean(1)<.01)
 zones=np.array([color[:,i*W//3:(i+1)*W//3].mean() for i in range(3)])
 parts=np.array([dark[i*H//3:(i+1)*H//3,:].mean() for i in range(3)])
 # Detect linework and dispersed marks, avoiding assumptions about statistical values.
 hor=int((dark.mean(1)>.58).sum());ver=int((dark.mean(0)>.58).sum())
 patch=px[::2,::2]
 bg=np.median(np.concatenate((px[0],px[-1],px[:,0],px[:,-1])),axis=0)
 points=sum(1 for a,b in find_objects(label((sat>47)&(lo<192))[0]) if 1<a.stop-a.start<=7 and 1<b.stop-b.start<=7)
 sig=hashlib.sha1(np.array(thumb.resize((42,32))).tobytes()).hexdigest()
 fp=np.packbits(np.asarray(thumb.convert('L').resize((24,16)))<215).tobytes().hex()
 return dict(w=w,h=h,colors=hexes,bg='#%02X%02X%02X'%tuple(bg.astype(int)),cols=cols,rows=rows,zone=int(zones.argmax()) if zones.max()>2*max(.01,zones.min()) else -1,dense=int(parts.argmax()) if parts.max()>1.9*max(.01,parts.min()) else -1,horiz=hor,vert=ver,points=points,ink=round(float(dark.mean()),4),chroma=round(float(color.mean()),4),sig=sig,fp=fp)
def traits(f):
 rows=filenames(f);target=D/'traits'/f.name
 if target.exists():return
 try:
  result={k:style(k) for k in rows}
  target.with_suffix('.part').write_text(json.dumps(result),'utf8');target.with_suffix('.part').replace(target)
 except Exception as e:print('ERROR',f.stem,e,flush=True)
def train():
 ids=json.loads((D/'samples.json').read_text())
 manual=dict(zip(ids,[keymap[s] for s in (ROOT/'tools/paper_labels.txt').read_text().split()]))
 assert len(ids)==600 and len(manual)>540
 vec=[];labels=[]
 for f in sorted(BOX.glob('*.json')):
  if not (V/(f.stem+'.npy')).exists():continue
  for id,v in zip(filenames(f),np.load(V/(f.stem+'.npy'))):
   if id in manual:vec.append(v);labels.append(manual[id])
 ref=np.load(V/'ref.npy')
 refmap='line band scatter bar interval paired box ecdf hist heatmap hexbin parity residual calibration pareto tornado route flow sankey'.split()
 pairs=dict(zip(refmap,'lasbssvljhsssssbmww'))
 pairs.update(dict(convergence='l',gantt='y',parallel='l',radar='k',waterfall='b',bump='l',stack='a',violin='v',ridge='j',calendar='h',correlation='h',tree='r',clusters='s',bubble='s',contour='c',surface='u',stream='c',voronoi='m',coverage='m',network='n',neural='n',roc='l',pr='l',confusion='h',rolling='y',learning='l',shap='s',acf='b',fan='a',ternary='z',rose='k',markov='n'))
 for v,row in zip(ref,json.loads((ROOT/'tmp/mt/atlas.json').read_text('utf8'))['rows']):
  nm=Path(row[4]).stem
  k=nm.split('-')[0] if nm.endswith(('-plate','-focus','-clay','-polar','-lagoon')) else nm
  if 'artwork' in row[4] or nm.startswith('art-'):code='flow'
  elif k=='sankey':code='sankey'
  elif k in pairs:code=keymap[pairs[k]]
  else:continue
  vec.append(v);labels.append(code)
 # Balanced, independent one-versus-rest models avoid the most frequent group dominating.
 x=np.array(vec);means=x.mean(0);x=normal(x-means)
 from sklearn.linear_model import LogisticRegression
 from sklearn.multiclass import OneVsRestClassifier
 from sklearn.metrics.pairwise import cosine_similarity
 model=OneVsRestClassifier(LogisticRegression(alpha=1/12,class_weight='balanced',max_iter=200)).fit(x,labels)
 txt=np.load(V/'text.npy')
 return manual,means,model,txt,x,np.array([keys.index(c) for c in labels])
def score(v,clf,rows):
 manual,means,m,txt,x,labs=clf
 vv=normal(v-means);nn=vv@x.T
 ts=v@txt.T
 scores=(ts-ts.mean(1,keepdims=True))*59
 pp=np.zeros((len(v),len(keys)))
 pp[:,:-1]=scores
 pp[:,keys.index('panel')]-=.43
 pp[:,keys.index('other')]-=.3
 pp[:,keys.index('tree')]-=.25
 pp[:,keys.index('timeline')]-=.48
 pp[:,keys.index('sankey')]-=.52
 pp[:,keys.index('band')]-=.27
 pp[:,keys.index('equation')]-=.18
 pp[:,[keys.index(c) for c in m.classes_]]+=.40*m.decision_function(vv)
 for i,row in enumerate(rows):
  title=row['title'].lower()
  for j,key in enumerate(keys):
   z=nn[i,labs==j]
   if len(z):pp[i,j]+=2.3*z.max()
   if key in meta and any(t and t in title for t in meta[key][3].split(',')):pp[i,j]+=2.15
  if re.match(r'^(?:fig|igure|gure)',title):pp[i,[keys.index(k) for k in ('text','table','equation','junk')]]-=1.45
  if re.match('^tab',title):pp[i,keys.index('table')]+=1.4
  if row['file'] in manual:pp[i,keys.index(manual[row['file']])]+=20
  order=pp[i].argsort()[::-1]
  best=keys[order[0]];alt=keys[order[1]]
  row.update(kind=best,alt=alt,margin=round(float(pp[i,order[0]]-pp[i,order[1]]),2),manual=row['file'] in manual)
def skill(row):
 k=row['kind'];a=row['traits'];name=meta[k][1];id=row['file']
 w=a['w'];h=a['h'];ratio=w/h
 frame=('宽幅横排' if ratio>=1.9 else '横向' if ratio>1.11 else '纵向' if ratio<.88 else '近方形')
 notes=[]
 if a['cols'] and len(a['cols'])<=3:notes.append('参考图横向约 '+ '、'.join(str(x)+'%' for x in a['cols'])+' 处有纵向留白，已有分区可沿此处对齐。')
 if a['rows'] and len(a['rows'])<=3:notes.append('沿高度约 '+'、'.join(str(x)+'%' for x in a['rows'])+' 处保留横向间隙，区分上下层次。')
 if a['dense']>=0:notes.append('原图的笔画重心在'+['上部','中段','下部'][a['dense']]+'，相反方向适当留白，避免将内容平均撑满。')
 if not notes:notes.append('保持主体连贯，四周等距留边，图例和标签优先占用已有空白。')
 if a['chroma']<=.004:paint='以灰阶为主，用字重、线型或纹理拉开层次。'
 else:
  paint='参考图的有色区域较少，强调色用于点线与关键标记。' if a['chroma']<.06 else '保留成片色块与未填色区域的反差。' if a['chroma']<.26 else '填色面积较大，相邻区域用明度差拉开，文字和边界保持可辨。'
  if a['zone']>=0:paint+='参考图的色彩主要集中在'+['左侧','中部','右侧'][a['zone']]+'，保持相近的视觉重心。'
 if a['points']>28:paint+='小标记较密，细化轮廓并降低重叠处的遮挡。'
 axes=('横向参考线' if a['horiz']>a['vert'] else '纵向分界线')+'保持平直细窄，与主图线条拉开粗细。' if 1<=max(a['horiz'],a['vert'])<=16 else '主图轮廓优先，辅助笔画降低对比。'
 return f"""---
name: mcm-paper-{id.lower()}
description: 借用参考图的构图、配色和图形笔触，仅控制外观。
---

# {name} · 外观参考

只借用同目录 reference.png 的视觉语言。用户另行指定图型、内容、文字和数据映射。忽略原文标题、题号、示例数值、扫描噪声与水印，不添加新的分析内容。

## 版面
采用{frame}画布，参考宽高比约 {ratio:.2f}∶1。保持绘图区原有比例，不拉伸坐标和地理轮廓。{''.join(notes)}

## 颜色与层次
背景参考 {a['bg']}，近似色板 {' / '.join(a['colors'])}。{paint}色板仅作参考，若含扫描底纹或水印颜色，以主体实际颜色为准。

## 绘制细节
{meta[k][5]}{axes}仅应用于原任务已包含的图元；若自动分类与图像不符，以参考图本身为准。对照参考图复核文字层级、留白与图例位置，缩到最终版面后保证可读。
"""
if __name__=='__main__' and 'style' in sys.argv:
 with cf.ProcessPoolExecutor(3) as ex:
  while True:
   todo=[p for p in BOX.glob('*.json') if not (D/'traits'/p.name).exists()]
   if todo:list(ex.map(traits,todo))
   elif (D/'finished').exists():break
   else:time.sleep(5)

def readall():
 rows=[];vectors=[];counts={}
 for f in sorted(BOX.glob('*.json'),reverse=True):
  vec=V/(f.stem+'.npy')
  if not vec.exists() or not (D/'traits'/f.name).exists():continue
  pages=json.loads(f.read_text('utf8'));features=json.loads((D/'traits'/f.name).read_text('utf8'))
  counts[f.stem]=len(pages)
  curr=[dict(a,page=j,traits=features[a['file']]) for j,p in enumerate(pages,1) for a in p['figs']]
  rows.extend(curr);vectors.extend(np.load(vec))
  if (R/f.name).exists():
   extras=json.loads((R/f.name).read_text('utf8'))
   if extras:
    for row in extras:row['traits']=style(row['file'])
    rows.extend(extras);vectors.extend(np.load(R/(f.stem+'.npy')))
 return rows,np.array(vectors),counts
def sortall():
 clf=train()
 rows,vec,counts=readall()
 for i in range(0,len(rows),500):score(vec[i:i+500],clf,rows[i:i+500])
 lookup={x['id']:x for x in cat}
 trash={'text','equation','junk','table'}
 seen={};buckets=collections.Counter()
 for row in rows:
  key=row['file'];a=row['traits'];row['id']=key.rsplit('-',2)[0]
  k=row['kind'];b=row['b'];t=row['title']
  caption=bool(re.match(r'(?i)^\s*(fig(?:ure)?\.?|igure|gure)\s*[. :\-]?\s*\d',t))
  if not caption and re.match(r'(?i)^\s*tab',t):t=''
  num=re.match(r'(?i)^\s*(?:fig(?:ure)?\.?|igure|gure)\s*[. :\-]?\s*(\d{1,3}(?:[.-]\d+)?[a-z]?(?![a-z]))',t)
  row['num']=num[1].rstrip('.') if num else ''
  row['title']=t.strip() if caption or t.startswith('(') else ''
  rationale=''
  if a['sig'] in seen:rationale='重复图像 '+seen[a['sig']]
  elif a['ink']<.001:rationale='空白图块'
  elif k in trash:
   if row['alt'] not in trash and (caption or (b[0] in [18,1] and b[1]>.51 and row['margin']<.52)) and not row['manual'] and k!='junk':
    row['kind'],row['alt']=row['alt'],k
    row['margin']=0
   else:rationale={'junk':'装饰、二维码或水印','table':'表格','equation':'公式','text':'文字片段'}[k]
  if not rationale:
   seen[a['sig']]=key
   if (a['w']/a['h']>7 or a['h']<86 or b[0] not in [1,18] or row['kind']=='photo' or row['margin']<.3 or not caption and b[1]<.42) and not row['manual']:row['review']=True
   # Group-level confidence controls ranking, not an attribution of quality to the paper.
   row['rank']=round(1.2*min(a['w']/810,1)+min(a['h']/400,1)+b[1]+.42*caption+.22*min(row['margin'],2)+.15*(a['chroma']>.01),3)
  row['reason']=rationale;buckets[rationale.split(' ')[0] if rationale else row['kind']]+=1
 print(len(counts),len(rows),sum(not r['reason'] for r in rows),buckets,flush=True)
 (D/'results.json').write_text(json.dumps(dict(rows=rows,counts=counts),ensure_ascii=False),'utf8')
 link=json.loads((D/'link.json').read_text('utf8'))
 vec=np.array([r.pop('vector') for r in link['rows']])
 score(vec,clf,link['rows'])
 (D/'linktypes.json').write_text(json.dumps(link,ensure_ascii=False),'utf8')
if __name__=='__main__' and 'classify' in sys.argv:sortall()
