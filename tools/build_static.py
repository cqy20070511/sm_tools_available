"""Build an account-free static release. Never start or import the desktop backend."""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import posixpath
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'deploy/site'
sys.path.insert(0, str(ROOT))
from app.principles import principles
from tools import build_workflows, static_expressions

TEXT = {'.md', '.txt', '.tex', '.py', '.json'}
REPO = 'https://github.com/cqy20070511/sm_tools_available/blob/main/'
STATIC_STYLES = ('static.css', 'static-tasks.css')
STATIC_SCRIPTS = ('static.js', 'static-tasks.js')
BOOK = 'guide/美赛读题与算法讲义.html'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


def load(path):
    return json.loads(read(path))


def merged(folder, names):
    return {key: value for name in names.split() for key, value in load(f'{folder}/{name}.json').items()}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value.encode('utf8'))


def save(path, obj):
    write(path, json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False))


def copy_file(name, dest):
    src = ROOT / name
    if not src.is_relative_to(ROOT) or src.resolve(strict=True) != src or not src.is_file():
        raise ValueError(f'无法发布文件 {name}')
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def public_catalog(files):
    # Match the desktop catalog without ranking dependencies or filesystem discovery.
    details = {}
    for line in read('corpus/lessons.txt').splitlines():
        if line.strip():
            key, name, tags, methods, hint = line.split('|')
            details[key] = dict(name=name, tags=tags.split(), methods=methods.split(), hint=hint)
    sources = {r['file']:r['source'] for r in load('corpus/downloads.json')
               if r['source'].startswith(('https://', 'http://'))}
    questions = load('corpus/problems.json')[::-1]
    guides = merged('corpus/guides', 'recent y1985 y1994 y2001 y2006 y2016 y2020')
    for q in questions:
        key = q['id']
        q.update(details[key])
        q['originals'] = {name:sources[name] for name in [q['file'], *q['attachments']] if name in sources}
        if q['file'] and q['url'].startswith(('https://','http://')):
            q['originals'].setdefault(q['file'], q['url'])
        if key not in guides:
            raise ValueError(f'缺少真题导读 {key}')
    papers = load('library/catalog.json')
    for paper in papers:
        paper['local_path'] = ''
    methods = load('methods/catalog.json') + load('methods/extended.json')
    lessons = merged('methods/lectures', 'decision dynamics optimization stats')
    theory = principles()
    for m in methods:
        m.update(lecture=lessons[m['id']], theory=theory[m['id']])
        if m.get('template') and 'methods/'+m['template'] not in files:
            raise ValueError('缺少模板 '+m['template'])
    docs = [dict(x, exists=True) for x in load('docs/desk.json') if x['path'] in files]
    docs.append(dict(group='工作台与索引', title='本地 MCP 接入与使用', path='docs/mcp.md',
                     note='通过自己的 Agent 调用工作台技能和配套材料。', exists=True))
    return dict(cases=questions, guides=guides, methods=methods, types=load('methods/types.json'),
                figures=load('figures/catalog.json'), artwork=load('artwork/catalog.json'),
                resources=load('docs/resources.json'), phrases=load('writing/phrases.json'),
                papers=papers, reading=load('library/close_reading.json'), docs=docs,
                observations=load('corpus/roles_evaluation.json').get('scores'),
                scores=load('corpus/evaluation.json')['holdout'], other=load('library/reading.json'),
                installs={k:False for k in ('app/e5/model_int8.onnx', 'corpus/ranker.npz',
                         'library/english_index.json', 'library/output/figure-study/index.json',
                         'library/output/figure-study/papers', 'corpus/text')})


def resources():
    # Explicit release inventory. Do not walk the user's data, paper or output folders.
    paths = set(read('deploy/resources.txt').splitlines())
    for row in load('figures/mcp-styles.json'):
        for style in row['styles']:
            name = style['image']
            if not re.fullmatch(r'(?:figures/(?:atlas|gallery)|artwork/previews)/(?:[\w-]+/)?[\w-]+\.(png|jpg)', name):
                raise ValueError('非法样图路径 '+name)
            paths.add(name)
    for path in paths:
        parts = path.split('/')
        if ('\\' in path or ':' in path or any(not p or p.startswith('.') for p in parts)
                or parts[0] not in {'README.md','docs','guide','writing','methods','artwork','figures',
                                    'lab','library','corpus','app','团队版使用与部署.md'}
                or 'output' in parts or path.startswith(('corpus/raw/','corpus/text/','writing/official/'))):
            raise ValueError('非法发布路径 '+path)
    return paths


def paper_index():
    # The legacy standalone index also contains local PDF links. Keep public sources only.
    page = read('library/index.html')
    page = re.sub(r'"local_path":"[^"]*"', '"local_path":""', page)
    if 'library/output/' in page:
        raise ValueError('独立论文索引中有本地文件地址')
    return (page.replace('["local","本地 PDF"],','')
            .replace('data.papers.filter(r=>r.local_path).length+" 份本地公开稿',
                     'data.papers.filter(r=>r.pdf_url).length+" 条公开稿链接'))


def article(name, files, md, public_links):
    text = read(name)
    if name=='writing/format.md':
        text = re.sub(r'\[官方 (Word|TeX) 本地副本\]\([^)]+\) · \[官网下载\]', r'[官方下载 \1]', text)
        text = text.replace('本地副本','官方来源')
    body = md.render(text) if name.endswith('.md') else '<pre>'+html.escape(text)+'</pre>'

    def rewrite(match):
        attr, path = match[1], html.unescape(match[2])
        if path.startswith(('https://','http://','#','mailto:')):
            return match[0]
        link = urlsplit(path)
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(link.path)))
        if target in public_links:
            addr = public_links[target]
        elif target.startswith(('writing/official/','library/output/','corpus/raw/','corpus/text/')):
            raise ValueError(f'{name} 缺少公开出处 {target}')
        elif target not in files:
            addr = REPO + quote(target) if not target.startswith(('/', '..')) else '/'
        elif Path(target).suffix in TEXT:
            addr = '/read/' + quote(target) + '.html'
        else:
            addr = '/files/' + quote(target)
        if link.fragment:
            addr += '#' + quote(link.fragment, safe='=')
        return attr + '="' + html.escape(addr, quote=True) + '"'

    body = re.sub(r'(href|src)="([^"]+)"', rewrite, body)
    title = html.escape(Path(name).name)
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 美赛工作台</title><link rel="stylesheet" href="/web/reader.css"></head>
<body><nav><a href="/">← 美赛工作台</a><a download href="/files/{quote(name)}">下载 {title} ↓</a></nav>
<main>{body}</main></body></html>"""


def web_assets(dest):
    page = read('app/web/index.html')
    page = page.replace('仅本机运行','静态网页版').replace('正在打开离线资料库','正在打开资料库')
    page = page.replace('href="/read/README.md"','href="/read/README.md.html"')
    page = page.replace('</head>', ''.join(f'<link rel="stylesheet" href="/web/{s}">' for s in STATIC_STYLES)+'</head>')
    page = page.replace('<script src="/web/expressions.js">','<script src="/web/expr-static.js"></script><script src="/web/expressions.js">')
    page = page.replace('<script src="/web/app.js">','<script src="/web/static.js"></script><script src="/web/app.js">')
    page = page.replace('<script src="/web/start.js">','<script src="/web/static-tasks.js"></script><script src="/web/start.js">')
    names = set(re.findall(r'(?:src|href)="/web/([\w.-]+)"', page))
    if not set(STATIC_SCRIPTS + ('expr-static.js',)) <= names:
        raise ValueError('页面缺少静态入口脚本')
    names.update(['reader.css','skillpayload.js','pdf.min.js','pdf.worker.min.js','KaTeX-LICENSE.txt','pdfjs-LICENSE.txt'])
    names.update(re.findall(r'[\w-]+\.woff2',read('app/web/katex.min.css')))
    for name in names - {'workindex.js','workpayload.js'}:
        copy_file('app/web/'+name, dest/'web'/name)
    build_workflows.build(output=dest/'web')
    write(dest/'index.html', page)


def populate(dest):
    files = resources()
    data = public_catalog(files)
    save(dest/'data/catalog.json', data)
    trials = load('tools/static_trials.json')
    if (set(trials)!={m['id'] for m in data['methods'] if m.get('template')} or
            {k:t['params'] for k,t in trials.items()}!=load('methods/examples/inputs.json')):
        raise ValueError('教学数据过期，请用完整本机环境运行 tools/build_static_trials.py')
    save(dest/'data/trials.json', trials)
    static_expressions.build(ROOT, dest)
    web_assets(dest)
    md = MarkdownIt('commonmark', {'html':False}).enable('table')
    public_links = {}
    for p in data['papers']:
        public_links['library/output/pdf/'+p['id']+'.pdf'] = p['pdf_url'] or p['archive_url'] or p['source_url']
    for r in data['resources']:
        if r['url'].startswith('https://www.contest.comap.com/'):
            public_links['writing/official/'+r['url'].rsplit('/',1)[-1]] = r['url']
    for name in sorted(files):
        target = dest/'files'/name
        if name=='library/index.html':
            write(target, paper_index())
        else:
            copy_file(name, target)
        if Path(name).suffix in TEXT:
            write(dest/'read'/(name+'.html'), article(name,files,md,public_links))
    # The two self-contained legacy readers have inline scripts. Only allow those exact bodies.
    hashes = set()
    for name in (BOOK, 'library/index.html'):
        content = (dest/'files'/name).read_text('utf8')
        for script in re.findall(r'<script>(.*?)</script>', content, flags=re.S):
            digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode('ascii')
            hashes.add("'sha256-" + digest + "'")
    write(dest/'_headers', read('deploy/headers.txt').replace('__INLINE_HASHES__',' '.join(sorted(hashes))))
    write(dest/'release.json', json.dumps(dict(mode='mcm-static', format=1)))
    print('Static release', {k:len(data[k]) for k in ('cases','methods','papers','docs')},
          'files', sum(p.is_file() for p in dest.rglob('*')))


def build():
    # Replace only our generated output. Never merge a stale backend build into the public site.
    parent = ROOT / 'deploy'
    if parent.resolve()!=parent or SITE.resolve()!=SITE or SITE.parent!=parent:
        raise ValueError('发布目录不能重定向')
    with tempfile.TemporaryDirectory(dir=parent, prefix='.static-') as temp:
        stage = Path(temp)
        populate(stage)
        if SITE.exists():
            marker = SITE/'release.json'
            if not marker.is_file() or json.loads(marker.read_text('utf8')).get('mode')!='mcm-static':
                raise ValueError('deploy/site 不是静态构建目录，已保留其中的文件。')
            shutil.rmtree(SITE)
        stage.rename(SITE)


def package():
    target = ROOT / 'MCM-Netlify-static.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(SITE.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(SITE).as_posix())
    print(target.name, target.stat().st_size, 'bytes')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zip',action='store_true',help='同时输出可直接上传的纯静态 ZIP')
    args = parser.parse_args()
    build()
    if args.zip:
        package()
