from pathlib import Path
import requests,zipfile,io,concurrent.futures as cf,sys
repos="""K-Dense-AI/scientific-agent-skills anticipate218/math-modeling-skill xuec699-sudo/math-modeling-skills leehahahaha/math-modeling-skill Lupynow/math-modeling-skills WuXinbo-bo/Math-model-skills EricssonResearch/academic-writing-review jin-s13/ai-research-writing-skill bahayonghang/academic-writing-skills DELONG-L/Academic-Paper-Skills Boom5426/Nature-Paper-Skills openai/skills anthropics/skills obra/superpowers jaakla/openmapstack-skills ShaishavMaisuria/research-paper-lifecycle-skills Research-Equality/RE-paper-writing Alto-R/nature-figure-craft HututuWorks/academic-figure qhy991/Scientific-Figure-Design""".split()
out=Path('library/tmp/skill-source')
out.mkdir(exist_ok=True,parents=True)
def download(repo):
 p=out/(repo.replace('/','@')+'.zip')
 try:
  if not p.exists():
   for branch in ['main','master']:
    r=requests.get(f'https://codeload.github.com/{repo}/zip/refs/heads/{branch}',timeout=38)
    if r.ok:
     z=zipfile.ZipFile(io.BytesIO(r.content));p.write_bytes(r.content);break
   else:print(repo,r.status_code,flush=True);return
  with zipfile.ZipFile(p) as z:
   print(repo,len([k for k in z.namelist() if k.endswith('/SKILL.md')]),[(k.split('/')[-1],z.read(k)[:50]) for k in z.namelist() if k.count('/')==1 and 'license' in k.lower()][:2],flush=True)
 except Exception as e:print(repo,str(e)[:100],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(7) as ex:list(ex.map(download,sys.argv[1:] or repos))
