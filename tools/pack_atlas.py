"""Rebuild the portable reference archive from the same records used by the UI."""
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile,ZIP_DEFLATED
from urllib.parse import quote
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def build():
 with tempfile.TemporaryDirectory() as tmp:
  test=Path(tmp)/'one.zip'
  manifest=Path(tmp)/'manifest.json'
  subprocess.run(['node','tests/atlas.cjs',str(test),str(manifest)],cwd=ROOT,check=True)
  with ZipFile(test) as z:
   assert not z.testzip()
  data=json.loads(manifest.read_text('utf8'))
  dest=ROOT/'科研生图样例与Skills.zip'
  with ZipFile(dest,'w',ZIP_DEFLATED) as z:
   index=['# 美赛科研生图参考库','每个目录含样图与外观 Skill。绘图需求另发给 Agent。原图仅作视觉参考，引用或分享时请保留 SOURCE.txt 和原许可。','']
   prev=''
   for cat,name,use,style,img,skill,credit in data['rows']:
    path=f'{cat}/{name}/{style}'
    filename='reference'+Path(img).suffix
    with Image.open(ROOT/img) as im:
     assert im.format==('JPEG' if filename.endswith('jpg') else 'PNG')
     im.verify()
    z.write(ROOT/img,path+'/'+filename)
    z.writestr(path+'/SKILL.md',skill)
    if credit:z.writestr(path+'/SOURCE.txt',credit)
    link=quote(path,safe='/')
    if prev!=name:index.extend(['',f'## {cat} · {name}',use,''])
    prev=name
    detail=' · [来源]('+link+'/SOURCE.txt)' if credit else ' · 基础配色'
    index.append(f'- [{style}]({link}/{filename}) · [外观 Skill]({link}/SKILL.md)'+detail)
   index+=['','## GitHub 资源','']+[f'- [{r[1]}](https://github.com/{r[1]})　{r[2]}' for r in data['repos']]
   z.writestr('索引.md','\n'.join(index))
  with ZipFile(dest) as z:
   assert len(z.namelist())==len(set(z.namelist())) and not z.testzip()
if __name__=='__main__':build()
