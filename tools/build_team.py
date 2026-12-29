"""Produce an allowlisted static frontend. No private assets or credentials."""
from pathlib import Path
import os,re,shutil
ROOT=Path(__file__).resolve().parents[1]
def build():
    src=ROOT/'app/web';dest=ROOT/'dist'
    (dest/'web/team.css').unlink(missing_ok=True)
    (dest/'web').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src/'pdfjs-LICENSE.txt',dest/'web/pdfjs-LICENSE.txt')
    for f in src.iterdir():
        if f.suffix not in ('.css','.woff2','.js','.svg'):continue
        target=dest/'web'/f.name
        if f.name in ('expressions.js','lecture.js','paper.js'):
            code=f.read_text('utf8')
            target.write_text(code.replace('本地改写','模型改写').replace('本机','服务器'),'utf8')
        else:shutil.copyfile(f,target)
    # Only dist is writable for the team server. A front-end-only checkout keeps the copied bundles.
    if (ROOT/'tools/build_workflows.py').exists() and (ROOT/'skills/catalog.json').exists():
        if __package__:
            from .build_workflows import build as build_skills
        else:
            from build_workflows import build as build_skills
        build_skills(output=dest/'web')
    html=(src/'index.html').read_text('utf8').replace('仅本机运行','网页版').replace('正在打开离线资料库','正在打开资料库')
    html=html.replace('<script src="/web/start.js">','<script src="/web/team.js"></script><script src="/web/start.js">')
    (dest/'index.html').write_text(html,'utf8')
    # Keep the original samples available on Netlify even with an older API host.
    samples=dest/'files/figures/atlas'
    samples.mkdir(parents=True,exist_ok=True)
    for sample in (ROOT/'figures/atlas').iterdir():
        if sample.suffix not in ('.png','.jpg'):continue
        shutil.copyfile(sample,samples/sample.name)
    # Publish the derived structure index only, never copy the local paper directory.
    index=ROOT/'library/anatomy-index.json'
    dest_index=dest/'files/library/anatomy-index.json'
    if index.is_file():
        dest_index.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(index,dest_index)
    else:dest_index.unlink(missing_ok=True)
    api=os.environ.get('TEAM_API_URL','').rstrip('/')
    if not api and os.environ.get('NETLIFY'):raise ValueError('请设置 TEAM_API_URL')
    if api and not re.fullmatch(r'https://[a-zA-Z0-9.-]+',api):raise ValueError('后端必须为 HTTPS 域名')
    rules=[f'/{x}/* {api}/{x}/:splat '+('200' if x=='files' else '200!') for x in ['api','files','read']] if api else []
    (dest/'_redirects').write_text('\n'.join(rules)+'\n','utf8')
    (dest/'_headers').write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  X-Frame-Options: SAMEORIGIN
  Content-Security-Policy: default-src 'self'; script-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'self'; base-uri 'none'
  Cache-Control: no-store
""",'utf8')
if __name__=='__main__':build()
