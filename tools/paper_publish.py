"""Build a private, local paper illustration index after paper_split."""
from paper_curate import *
import csv,os,shutil
def read(key):
 return json.loads((D/(key+'.json')).read_text('utf8'))
base=read('results')
counts=base['counts']
rows=base['rows']
splits=read('splits')
patches=[
{0:'bar',5:'network',21:'line',36:'box',37:'band',38:'band',42:'flow',54:'panel',58:'panel',68:'network',88:'line',90:'radar',97:'line',101:'band',102:'line',103:'scatter',104:'mechanism',109:'flow',119:'network'},
{0:'mechanism',9:'mechanism',21:'geometry'},
{0:'mechanism',1:'line',2:'tree',8:'junk',9:'pie',10:'panel',11:'scatter',13:'heatmap',14:'table',19:'table',21:'box',27:'junk',28:'table',32:'junk',43:'junk',49:'line',51:'band',54:'network',58:'flow',60:'line',62:'text',64:'table',65:'line',66:'network',67:'junk',68:'junk',79:'table',82:'flow',83:'geometry',85:'line',86:'table',87:'table',89:'geo',92:'line',93:'box',96:'panel',97:'surface',98:'heatmap',100:'table',101:'panel',105:'other',106:'geometry',108:'route',109:'hist',115:'table',118:'geometry'},
{8:'geo'},{0:'panel',4:'other',5:'flow',16:'line',20:'other',25:'heatmap',29:'other',32:'bar',36:'other',39:'tree'}]
fix={}
for n,patch in enumerate(patches,1):
 files=read('check'+str(n))
 for i,k in patch.items():fix[files[i]]=k
high={
'2026-D-2608869-013-s7':('scatter','主体为深蓝小点，顶部贴合深蓝边缘柱，右边贴合青色横柱。两条边缘带分别与主轴对齐，共用刻度边界。'),
'2026-D-2608869-013-s8':('bar','用密排的深蓝直柱形成底层，红色细折线压在柱面前景，两侧轴标与各自图层呼应。'),
'2026-D-2608869-022-1':('bar','横条以中间轴为界向两侧延伸，青绿与珊瑚色对应左右，同行条形中心线保持一致。'),
'2025-E-2508861-005-1':('flow','先按层级划分浅色大框，再把同层节点对齐。连线尽量从框边中点出入，跨组路径走组间留白。'),
'2025-C-2510006-007-1':('scatter','用小圆点形成疏密分明的点群，组间保留空隙，注释放在稀疏区域，用短引线指向对应簇。'),
'2024-E-2413552-021-1':('radar','细同心圆后置，淡紫色半透明多边形叠在网格上，外沿加深。轴端文字沿圆周向外排开。'),
'2024-E-2413552-022-1':('line','两幅折线图对齐基线和顶沿，彩色折线保留转折，图例按相同顺序摆放，组间留出一列窄白边。'),
'2024-C-2416613-008-1':('heatmap','矩阵单元排紧，右侧竖直色条与矩阵等高，色条明显窄于主体，轴端文字与格心对齐。')}
trash={'table','junk','text','equation'}
children=collections.defaultdict(list)
for r in splits:
 if r['kind'] not in trash:children[r['parent']].append(str(r['num']))
 r['review']=r['margin']<.30
rows+=splits
link=read('linktypes')
lid='2025-E-2521959'
counts[lid]=link['pages']
palette={r['file']:r['colors'] for r in read('link-colors')}
for i,r in enumerate([r for r in link['rows'] if r['title']],1):
 r.update(id=lid,num=str(i),title='',linkOnly=True,reason='',review=True,rank=1,kind='other' if i==11 else r['kind'])
 rows.append(r)
papers={p['id']:{**{k:p.get(k) for k in ('award','title','topic_zh','access','source_url','year','problem','team')},'link':p.get('archive_url') or p.get('pdf_url') or p.get('source_url'),'pages':counts.get(p['id'],0),'count':0,'review':0} for p in cat}
kinds={k:dict(name=m[1],fit=m[4]) for k,m in meta.items() if k not in trash}
items=[];seen=set();decisions=[]
def csvfile(name,data):
 with (ROOTOUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f).writerows([[("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for v in row] for row in data])
for r in rows:
 f=r['file'];pid=r['id'];p=papers[pid]
 if f in fix:r.update(kind=fix[f],reason='',review=False,manual=True)
 if len(children[f])>1:r.update(kind='panel',num='+'.join(children[f]),title='',combo=True,reason='')
 if f in high:r.update(kind=high[f][0],review=False,rank=6,reason='',manual=True)
 k=r['kind'];only=r.get('linkOnly',False)
 if k in trash:r['reason']=r['reason'] or '非插图 '+k
 if not only and not r['reason']:
  sig=r['traits']['sig']
  if sig in seen:r['reason']='重复图像'
  seen.add(sig)
 decisions.append([pid,f,r['page'],r['num'],k,r['reason'] or ('原文定位' if only else '待复核' if r.get('review') else '收录'),r.get('manual',False),r.get('parent','')])
 if r['reason']:continue
 folder=ROOTOUT/'figures'/k/f
 folder.mkdir(exist_ok=True,parents=True)
 if only:
  w,h=r['size'];colors=palette.get(f,[])
  md=f"---\nname: mcm-paper-{f.lower()}\ndescription: 只借用原图的视觉样式。\n---\n\n# {meta[k][1]} · 外观参考\n\n参照 SOURCE.txt 对应原文页的第 {r['num']} 图，仅借用版式和配色，内容与数据由用户另行指定。画幅宽高比约 {w/h:.2f}∶1。参考色板 {' / '.join(colors) or '灰阶'}。{meta[k][5]}只保留适用于目标图的视觉元素，忽略水印、原图标题与数值。\n"
 else:
  colors=r['traits']['colors']
  src=IMG/(f+'.png');dst=folder/'reference.png'
  if not dst.exists():
   try:os.link(src,dst)
   except OSError:shutil.copyfile(src,dst)
  md=skill(r)
  if f in high:md=md.replace('## 绘制细节\n','## 绘制细节\n'+high[f][1]+'\n')
 (folder/'SKILL.md').write_text(md,'utf8')
 (folder/'SOURCE.txt').write_text(f"{pid} · {p['award']} · PDF p.{r['page']} · {r['num'] or f}\n{p['title'] or p['topic_zh']}\n{p['link']}\n{p['source_url']}\n仅作本地学习参考，版权归原作者。图号与分类经自动识别，请以原文为准。\n",'utf8')
 items.append({**{x:r[x] for x in ['file','id','page','kind','title','num','review','combo','linkOnly','parent'] if r.get(x)},'colors':colors,'rank':r.get('rank',2)})
 p['count']+=1;p['review']+=int(bool(r.get('review')))
items.sort(key=lambda a:(bool(a.get('review')),-a['rank']))
csvfile('audit.csv',[['论文','奖项','来源类型','PDF页数','图块含组合及定位','待复核含定位','处理状态','原文或结果链接']]+[[pid,p['award'],p['access'],p['pages'],p['count'],p['review'],'仅原文定位' if pid==lid else '已扫描' if p['pages'] else '无全文',p['link']] for pid,p in papers.items()])
csvfile('decisions.csv',[['论文','候选','PDF页','图号','分类','处理','人工标注','组合来源']]+decisions)
(ROOTOUT/'index.json').write_text(json.dumps(dict(items=items,kinds=kinds,papers=papers),ensure_ascii=False,separators=(',',':')),'utf8')
print(len(items),len(counts),sum(counts.values()),collections.Counter(x['kind'] for x in items),[sum(bool(x.get(k)) for x in items) for k in ['review','combo','parent','linkOnly']])
print([i for i in counts if not papers[i]['count']])
