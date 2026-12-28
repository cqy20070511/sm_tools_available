"""Build the offline Skill catalog without running any downloaded code."""
from skill_fetch import out
from zipfile import ZipFile
from pathlib import Path,PurePosixPath
import base64,json,re,gzip,collections
web=Path('app/web')
index=[];payload={}
def encode(b):return base64.b64encode(b).decode('ascii')
archives={p.stem.split('@')[0]:p for p in out.glob('*.zip')}
ao=ZipFile(archives['openai'])
apache=next(ao.read(k) for k in ao.namelist() if k.endswith('/jupyter-notebook/LICENSE.txt'))
for line in Path('tools/skill_menu.txt').read_text('utf8').splitlines():
 if not line:continue
 if line.startswith('#'):
  group,need,check=line[1:].split('|');continue
 owner,key,title,description=line.split(' ',3)
 p=archives[owner];repo=p.stem.replace('@','/')
 with ZipFile(p) as z:
  path,=[s[:-8] for s in z.namelist() if s.endswith('/'+key+'/SKILL.md')]
  root=path.split('/')[0]+'/'
  sha=z.comment.decode();assert re.fullmatch('[a-f0-9]{40}',sha)
  files={}
  def include(prefix,target):
   for f in z.infolist():
    if not f.filename.startswith(prefix) or f.is_dir():continue
    n=target+f.filename[len(prefix):]
    if '__pycache__' in n or n.endswith(('.pyc','.DS_Store')):continue
    assert not set(PurePosixPath(n).parts)&{'..','.git'} and not n.startswith('/') and '\\' not in n and ':' not in n
    assert f.file_size<4000000 and (f.external_attr>>28)!=10,n
    files[n]=z.read(f)
  include(path,key+'/')
  if key=='math-modeling-solver':include(path.rsplit(key,1)[0]+'math-modeling-paper/references/', 'math-modeling-paper/references/')
  if key=='paper-figures-tables':include(root+'paper-policy/','paper-policy/')
  t=files[key+'/SKILL.md'].decode('utf8')
  assert t.startswith('---') and 'description:' in t and len(t)>500,key
  if owner!='openai':
   for l in ['LICENSE','LICENSE.md','LICENSE-docs','LICENSE-APACHE','NOTICE']:
    if root+l in z.namelist():files[key+'/UPSTREAM-'+l+'.txt']=z.read(root+l)
  lic='Apache-2.0' if owner=='openai' else 'CC BY 4.0 + MIT' if owner=='Alto-R' else 'MIT'
  if owner=='K-Dense-AI':
   spec=re.search('(?m)^license: (.+)',t)[1]
   lic='Apache-2.0' if 'Apache' in spec else 'BSD-3-Clause' if 'BSD' in spec else 'Matplotlib' if key=='matplotlib' else 'MIT'
   if lic=='Apache-2.0':files[key+'/Apache-2.0.txt']=apache
   if (out/(key+'.txt')).exists():files[key+'/LIBRARY-LICENSE.txt']=(out/(key+'.txt')).read_bytes()
  url='https://github.com/'+repo+'/tree/'+sha+'/'+path[len(root):].rstrip('/')
  files[key+'/SOURCE.txt']=f"{repo}\n{url}\n{sha}\n{lic}\nOriginal skill files, with additional attribution and applicable license notices. Check tool and dataset licenses separately.\n".encode()
  for n,b in files.items():
   if b[:2] in [b'MZ',b'\x7fE']:raise ValueError(n)
  index.append(dict(id=key,title=title,desc=description,group=group,need=need,check=check,repo=repo,url=url,sha=sha,license=lic,count=len(files),scripts=sum(n.endswith(('.py','.sh','.js','.m','.R','.ipynb')) for n in files)))
  payload[key]={n:encode(v) for n,v in files.items()}
  if len(t)<1100:print('short',key)
def js(data):return json.dumps(data,ensure_ascii=False,separators=(',',':'))
(web/'skillindex.js').write_text('const gitSkills='+js(index)+';\n','utf8')
# Data only. Fetch as text, never import upstream content as JS.
(web/'skillpayload.js').write_text(js(encode(gzip.compress(js(payload).encode(),mtime=0)))+';\n','ascii')
print(len(index),len(set(i['repo'] for i in index)),sum(i['count'] for i in index),(web/'skillpayload.js').stat().st_size,collections.Counter(Path(x).suffix for d in payload.values() for x in d))
