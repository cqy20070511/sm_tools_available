"""Local workbench. The browser can only open catalogued content or files from local output jobs."""
from __future__ import annotations
import os,time,tempfile,threading,subprocess,secrets,sys,json,re,hashlib,traceback,io,zipfile
from pathlib import Path
from urllib.parse import urlsplit,unquote,quote
from flask import Flask,request,abort,send_file,jsonify,g,has_request_context
from werkzeug.exceptions import HTTPException
from markdown_it import MarkdownIt
from app.reading import ROOT,read_document
from app import ai
from app.narrative import collections,guide_for
WEB=ROOT/'app/web'
OUTPUT=ROOT/'output'
DRAW=threading.Lock()
PDF=threading.Lock()
os.environ.setdefault('MPLBACKEND','Agg')
app=Flask(__name__,static_folder=None)
app.config.update(MAX_CONTENT_LENGTH=68*1024**2,MAX_FORM_MEMORY_SIZE=2*1024**2,TRUSTED_HOSTS=['127.0.0.1','localhost'])
app.json.ensure_ascii=False
app.json.sort_keys=False
def job_root():
    return getattr(g,'job_root',OUTPUT) if has_request_context() else OUTPUT
def asset_path(path):
    if has_request_context() and hasattr(g,'job_root'):
        if isinstance(path,Path) and path.resolve().is_relative_to(job_root()):return path.resolve()
        parts=str(path).replace('\\','/').split('/')
        if any(k in ('','.','..') or ':' in k or k.startswith('.') or k.endswith((' ','.')) for k in parts):abort(404)
        if parts[0]=='output':
            base=job_root()
            p=base.joinpath(*parts[1:]).resolve()
            if not p.is_relative_to(base):abort(404)
            return p
        if (ROOT/path).resolve().is_relative_to(OUTPUT):abort(404)
    return ROOT/path
def load(path,default=None):
    p=asset_path(path)
    return json.loads(p.read_text('utf-8-sig')) if p.is_file() else default
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
@app.before_request
def protect():
    if app.config.get('TEAM_MODE'):
        from app.team import protect_team
        return protect_team()
    if request.method=='POST':
        origin=request.headers.get('Origin')
        if (origin and origin!=request.host_url.rstrip('/')) or request.headers.get('X-MCM')!='local':abort(403)
@app.after_request
def headers(resp):
    resp.headers['Cache-Control']='no-store'
    resp.headers['X-Content-Type-Options']='nosniff'
    resp.headers['Referrer-Policy']='no-referrer'
    resp.headers['X-Frame-Options']='SAMEORIGIN'
    if request.path=='/' or request.path.startswith('/read/'):
        resp.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'self'"
    return resp
@app.errorhandler(Exception)
def fail(e):
    if isinstance(e,HTTPException):
        msg={413:'文件过大，限 65 MiB。',403:'仅允许工作台自身发起本地请求。',404:'文件暂不可用，请检查本地资料目录。'}.get(e.code,e.description)
        return jsonify(error=msg),e.code
    if isinstance(e,subprocess.TimeoutExpired):return jsonify(error='本次计算超过时间限制。请减小输入规模。'),408
    if isinstance(e,(ValueError,TypeError,KeyError,IndexError,ArithmeticError,zipfile.BadZipFile,json.JSONDecodeError)):
        return jsonify(error=str(e)[:390] or '输入有误，请检查字段与数据。'),400
    traceback.print_exc()
    return jsonify(error='这次处理未完成。'+str(e)[:250]),500
def resolve(path):
    p=asset_path(path).resolve()
    if app.config.get('TEAM_MODE') and p.is_relative_to((ROOT/'corpus/raw').resolve()):
        from app.team import preview_files
        if request.endpoint!='files' or p.name not in preview_files() or p.parent!=(ROOT/'corpus/raw').resolve():abort(404)
    if p.is_relative_to((ROOT/'library/output/figure-study').resolve()):
        if request.remote_addr not in ('127.0.0.1','::1') or urlsplit(request.host_url).hostname not in ('127.0.0.1','localhost','::1'):abort(404)
    if not p.is_file():abort(404)
    if p.is_relative_to(job_root()):rel=Path('output')/p.relative_to(job_root())
    elif p.is_relative_to(ROOT):rel=p.relative_to(ROOT)
    else:abort(404)
    if any(k.startswith('.') or k in ('tmp','__pycache__') for k in rel.parts):abort(404)
    dirs={'docs','library','corpus','figures','methods','artwork','skills','writing','lab','output','guide'}
    if rel.parts[0] not in dirs and rel.as_posix()!='README.md':abort(404)
    ext=p.suffix.lower()
    if ext not in {'.json','.md','.png','.jpg','.webp','.pdf','.docx','.tex','.tsv','.txt','.csv','.xlsx','.zip','.svg','.css','.js','.html','.py','.yml'}:abort(404)
    if ext in ('.html','.js','.css') and not (rel.as_posix().startswith('figures/gallery/') or rel.as_posix() in ('library/index.html','guide/美赛读题与算法讲义.html')):abort(404)
    return p
@app.get('/')
def home():return send_file(WEB/'index.html')
@app.get('/web/<name>')
def static_item(name):
    if not re.fullmatch(r'[\w.-]+\.(?:css|js|svg|woff2)',name):abort(404)
    return send_file((ROOT/'dist/web' if app.config.get('TEAM_MODE') else WEB)/name)
@app.get('/files/<path:name>')
def files(name):
    p=resolve(name);ext=p.suffix.lower()
    return send_file(p,as_attachment=bool(request.args.get('download')) or ext in ('.tex','.xlsx','.docx','.csv','.tsv','.zip','.py','.svg'),conditional=True)
@app.get('/read/<path:name>')
def article(name):
    p=resolve(name)
    if p.suffix not in ('.txt','.md','.tex','.py','.json'):abort(404)
    import html
    txt=p.read_text('utf-8-sig')
    md=MarkdownIt('commonmark',{'html':False,'linkify':False}).enable('table')
    def link(match):
        typ,v=match[1],html.unescape(match[2])
        if v.startswith(('https://','http://','#')):return match[0]
        parsed=urlsplit(v)
        local=(p.parent/unquote(parsed.path)).resolve()
        if not local.is_relative_to(ROOT) and not local.is_relative_to(job_root()):return typ+'="#"'
        target=rel(local)
        prefix='/read/' if local.suffix in ('.md','.txt','.json','.py','.tex') else '/files/'
        return typ+'="'+prefix+quote(target)+('#'+quote(parsed.fragment,safe='=') if parsed.fragment else '')+'"'
    body=md.render(txt) if p.suffix=='.md' else '<pre>'+html.escape(txt)+'</pre>'
    body=re.sub(r'(href|src)="([^"]+)"',link,body)
    tools='<a href="/" class="back">← 美赛工作台</a>'
    title=p.name
    if p.name in ('analysis.md','evidence.md') and re.fullmatch(r'\d{8}-\d{6}-problem-[0-9a-f]{6}',p.parent.name):
        ident=p.parent.name
        tools+='<a class="btn mini" href="/#job/'+ident+'">返回历史记录</a>'
        key=load(f'output/{ident}/work.json',{}).get('data',{}).get('key')
        if key and re.fullmatch(r'\d{4}[A-Z]',key) and guide_for(key):
            tools+='<a class="btn mini" href="/#read/'+key+'">分段阅读与原文对照</a>'
        if txt.startswith('# '):title=txt.splitlines()[0][2:130]
    return '<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><link rel="stylesheet" href="/web/style.css"><main class="reader prose"><div class="buttons readerTools">'+tools+'</div>'+body+'</main></html>'
LABELS={'review':'论文比对','layout':'格式排版','chart':'数据绘图','illustrate':'文字生图','lab':'数据实验','method':'算法试算','edit':'英文修改','disclosure':'AI 使用报告'}
def make_job(op):
    folder=job_root()/(time.strftime('%Y%m%d-%H%M%S-')+op+'-'+secrets.token_hex(3))
    folder.mkdir(parents=True);return folder
def rel(p):
    p=Path(p).resolve()
    if has_request_context() and hasattr(g,'job_root') and p.is_relative_to(job_root()):return 'output/'+p.relative_to(job_root()).as_posix()
    return p.relative_to(ROOT).as_posix()
def file_item(p):return {'name':p.name,'path':rel(p),'bytes':p.stat().st_size}
def finish(folder,op,title,info,report='',log=None):
    if log:
        log.setdefault('purpose',{'lab':'Organizing numerical results','edit':'Language editing','illustrate':'Planning a schematic'}.get(op,LABELS[op]))
        save(folder/'ai-record.json',log)
        from app.assistant import ai_report
        (folder/'ai-use-draft.md').write_text(ai_report([log]),encoding='utf8')
    if report:(folder/'analysis.md').write_text(report,encoding='utf8')
    base=dict(id=folder.name,type=op,label=LABELS[op],title=title[:105],time=time.strftime('%Y-%m-%d %H:%M:%S'))
    details={**base,'data':info}
    save(folder/'work.json',details)
    links=[file_item(p) for p in sorted(folder.glob('*')) if p.is_file() and p.name!='entry.json']
    if (folder/'thumbnails').exists():base['thumbnails']=rel(folder/'thumbnails')
    base['files']=links
    save(folder/'entry.json',base)
    return jsonify({**base,'data':info})
def history():
    return [json.loads(p.read_text('utf8')) for p in sorted(job_root().glob('*/entry.json'),reverse=True)[:80] if p.stat().st_size]
@app.get('/api/history')
def history_page():return jsonify(history())
@app.get('/api/history/<key>')
def history_item(key):
    if not re.fullmatch(r'\d{8}-\d{6}-[a-z]+-[0-9a-f]{6}',key):abort(404)
    meta=load(f'output/{key}/entry.json')
    if not meta:abort(404)
    item={**load(f'output/{key}/work.json'),**meta}
    if item['type']=='problem' and item['data'].get('key'):
        updated=guide_for(item['data']['key'])
        if updated:item['data']['guide']=updated
    return jsonify(item)
@app.get('/api/mcp/info')
def mcp_info():
    # Local launcher settings should never leak via a team deployment or remote proxy.
    if app.config.get('TEAM_MODE') or request.remote_addr not in ('127.0.0.1','::1'):
        abort(404)
    from importlib.metadata import PackageNotFoundError, version
    try:
        installed=version('mcp').startswith('2.') and (ROOT/'mcp_server.py').is_file()
    except PackageNotFoundError:
        installed=False
    return jsonify(local=True,root=str(ROOT),installed=installed,command=sys.executable,
                   args=['-B','-X','utf8',str(ROOT/'mcp_server.py')])

@app.get('/api/ping')
def ping():return jsonify(app='MCM-lab',version=1,root=hashlib.sha256(str(ROOT).encode()).hexdigest()[:10])
@app.get('/api/models')
def model_list():return jsonify(ai.models())
@app.get('/api/expressions')
def expressions():
    from writing.expression_search import index
    return jsonify(index().data)
@app.post('/api/expressions/search')
def expression_search():
    from writing.expression_search import index
    options=request.get_json()
    if not isinstance(options,dict):raise ValueError('请提供待检索的句子。')
    return jsonify(index().query(options.get('text','')))
@app.post('/api/expressions/interpret')
def expression_interpret():
    from writing.expression_search import index
    options=request.get_json()
    if not isinstance(options,dict):raise ValueError('请提供一句中文')
    return jsonify(index().interpret(options.get('text'),options.get('model'),options.get('chosen')))
@app.get('/api/catalog')
def catalog():
    from app.ranking import cases
    questions=[dict(c) for c in cases()[::-1]]
    allowed=None
    if app.config.get('TEAM_MODE'):
        from app.team import preview_files
        allowed=preview_files()
    sources={r['file']:r.get('source') for r in load('corpus/downloads.json',[])}
    for c in questions:
        c['originals']={}
        for f in [c.get('file'),*c.get('attachments',[])]:
            if not f:continue
            if (allowed is None or f in allowed) and (ROOT/'corpus/raw'/f).is_file():
                c['originals'][f]='corpus/raw/'+f
            elif str(sources.get(f)).startswith(('https://','http://')):
                c['originals'][f]=sources[f]
    d=load('library/catalog.json',[])
    for paper in d:
        if paper.get('local_path') and not (ROOT/paper['local_path']).is_file():
            paper['local_path']=''
    docs=load('docs/desk.json',[])
    for i in docs:i['exists']=(ROOT/i['path']).exists()
    all_methods=load('methods/catalog.json')+load('methods/extended.json',[])
    lessons=collections('methods/lectures')
    from app.principles import principles
    theory=principles()
    for m in all_methods:
        m['lecture']=lessons[m['id']]
        m['theory']=theory[m['id']]
    return jsonify(cases=questions,guides=collections('corpus/guides'),methods=all_methods,types=load('methods/types.json'),
        figures=load('figures/catalog.json'),artwork=load('artwork/catalog.json',{}),resources=load('docs/resources.json'),
        phrases=load('writing/phrases.json',[]),papers=d,reading=load('library/close_reading.json',[]),
        docs=docs,observations=load('corpus/roles_evaluation.json',{}).get('scores'),scores=load('corpus/evaluation.json')['holdout'],
        other=load('library/reading.json',[]),installs={k:(ROOT/k).exists() for k in ['app/e5/model_int8.onnx','corpus/ranker.npz','library/english_index.json','library/output/figure-study/index.json','library/output/figure-study/papers','corpus/text']})
@app.get('/api/question/<key>')
def question(key):
    from app.ranking import read_case
    source=read_case(key)
    if request.args.get('rows')=='1':
        from app.reading import analyze_lines
        return jsonify(rows=[{'id':row['id'],'text':row['text']} for row in analyze_lines(source)])
    return jsonify(text=source)
@app.get('/api/example/<key>')
def example(key):
    from methods import example,catalog
    if key not in catalog():abort(404)
    return jsonify(example(key))
def input_path(tmp,data,allowed):
    f=request.files.get('file')
    if f and f.filename:
        name=re.split(r'[/\\]',f.filename)[-1]
        ext=Path(name).suffix.lower()
        if ext not in allowed:raise ValueError('不支持此文件类型。请选择 '+' / '.join(sorted(allowed)))
        path=Path(tmp)/('input'+ext)
        f.save(path)
        if not path.stat().st_size:raise ValueError('上传的是空文件。')
        return path,name
    ref=data.get('sample','')
    if ref:
        path=resolve(ref)
        if path.suffix.lower() not in allowed:raise ValueError('示例文件类型不符。')
        return path,path.name
    return None,''
def ensure_table(p):
    if not p:raise ValueError('请先选择数据文件。')
    if p.suffix.lower()=='.xlsx':
        from app.reading import check_zip
        check_zip(p)
def safe_md(value):
    return MarkdownIt('commonmark',{'html':False}).enable('table').render(value)
@app.post('/api/run/<op>')
def run(op):
    if op not in set(LABELS)|{'columns','render'}:abort(404)
    data=request.get_json() if request.is_json else json.loads(request.form.get('options','{}'))
    if not isinstance(data,dict):raise ValueError('参数格式错误。')
    if op=='render':return jsonify(html=safe_md(str(data.get('text',''))[:150000]))
    model=data.get('model','')
    with tempfile.TemporaryDirectory(prefix='mcm-') as tmp:
        path,name=input_path(tmp,data,{'.pdf','.docx','.md','.tex','.txt'} if op in ('layout','review') else {'.csv','.tsv','.xlsx'})
        text=data.get('text','')
        if len(text)>350000:raise ValueError('输入过长，请分段。')
        if op=='columns':
            ensure_table(path)
            from lab import inspect_table
            return jsonify(inspect_table(path,sheet=data.get('sheet','')))
        if op in ('layout','review'):
            key=data.get('question','')
            with PDF:
                if op=='layout':
                    from writing.layout import inspect,report
                    folder=make_job(op)
                    result=inspect(path=path,folder=folder/'thumbnails',text=text,filename=name,problem=data.get('problem',''),team=data.get('team','').strip(),year=int(data.get('year',2027)),used_ai=data.get('used_ai','unknown'),names=data.get('names',''))
                else:
                    from writing.review import review,report
                    result=review(path=path,text=text,filename=name,problem=data.get('problem',''),question=key,ids=data.get('ids') or None)
                    folder=make_job(op)
            return finish(folder,op,name or (text[:56] if text else '草稿'),result,report(result))
        if op=='method':
            key=data['method']
            from methods import catalog
            if key not in catalog():raise ValueError('请从算法目录中选择可试算的算法。')
            inp=json.dumps(data.get('params'),ensure_ascii=False,allow_nan=False)
            if len(inp)>120000:raise ValueError('在线试算输入过长，请用本地命令行运行。')
            r=subprocess.run([sys.executable,'-X','utf8','-m','app.worker',key],input=inp,encoding='utf-8',timeout=48,capture_output=True,cwd=ROOT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if r.returncode:raise ValueError(r.stderr.strip().splitlines()[-1][:240] if r.stderr else '试算没有完成，请核对参数。')
            answer=json.loads(r.stdout)
            folder=make_job(op);save(folder/'inputs.json',data.get('params'));save(folder/'outputs.json',answer)
            return finish(folder,op,catalog()[key]['title'],dict(output=answer,params=data.get('params'),method=key))
        if op=='lab':
            from lab import analyze
            from app.assistant import summarize
            ensure_table(path);folder=make_job(op)
            result=analyze(path,folder,**{k:data.get(k,'') for k in ('group','target','actual','predicted','baseline','time_col','unit','sheet')})
            result['files']=[Path(i).name for i in result['files']]
            log=None
            if model:
                try:
                    answer=summarize(result['prompt'],model,result['english']);log=answer.pop('log')
                    result['ai']=answer
                    save(folder/'suggestion.json',answer)
                except Exception as e:result['warnings'].append('模型未完成，保留原始统计结果。'+str(e)[:100])
            result['html']=safe_md(result['markdown'])
            return finish(folder,op,name,result,log=log)
        if op=='chart':
            ensure_table(path)
            if path.suffix.lower()!='.csv':raise ValueError('图表请提供 CSV，表格可先在数据实验页导出 CSV。')
            from figures import render_chart
            folder=make_job(op)
            with DRAW:
                y=render_chart(path,folder,chart=data['chart'],style=data['style'],mapping=data.get('mapping'),title=data.get('title',''),xlabel=data.get('xlabel',''),ylabel=data.get('ylabel',''),note=data.get('note',''),paper=bool(data.get('paper')))
            return finish(folder,op,data.get('title') or name,dict(chart=data['chart'],style=data['style'],image=rel(y['png']),meta=load(y['meta']),mapping=data.get('mapping')))
        if op=='illustrate':
            from artwork import generate
            folder=make_job(op)
            limit=65536 if text.lstrip().startswith('{') else 7000
            if len(text)>limit:raise ValueError(f'示意图输入请控制在 {limit} 字符内。')
            with DRAW:y=generate(text,folder,kind=data['kind'],style=data['style'],model=model)
            return finish(folder,op,text.splitlines()[0] if text else '示意图',dict(image=rel(y['files'][0]),spec=y['spec'],warnings=y['warnings'],kind=data['kind'],style=data['style']),log=y.get('log'))
        if op=='edit':
            from app.assistant import revise
            y=revise(text,section=data.get('section','Results'),model=model);log=y.pop('log',None)
            folder=make_job(op)
            (folder/'editor-prompt.txt').write_text(y['prompt'],encoding='utf8')
            if y.get('revised'):
                fname='needs-review.txt' if any(y['checks'].values()) else 'revision.txt'
                (folder/fname).write_text(y['revised'],encoding='utf8')
            return finish(folder,op,text[:48],y,log=log)
        if op=='disclosure':
            from app.assistant import ai_report
            logs=[]
            for key in data.get('jobs',[]):
                if not re.fullmatch(r'\d{8}-\d{6}-[a-z]+-[0-9a-f]{6}',key):raise ValueError('历史记录标识有误')
                item=load(f'output/{key}/ai-record.json')
                if item:logs.append(item)
            if data.get('manual'):logs.append(data['manual'])
            if not logs:raise ValueError('请先选择使用记录或填入实际工具。')
            md=ai_report(logs)
            return finish(make_job(op),op,'AI 使用报告草稿',dict(text=md,number=len(logs)),md)
