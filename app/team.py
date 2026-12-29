"""Team entry point only. Desktop startup does not import this module."""
import os,time,json,secrets,threading
from urllib.parse import urlsplit
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from flask import request,current_app,g,jsonify,abort,send_file
from itsdangerous import URLSafeTimedSerializer,BadData

ROOT=Path(__file__).resolve().parents[1]
DATA=(ROOT/'.team').resolve()
COOKIE='mcm_visitor_v1'
pending={}
mutex=threading.Lock()
workers=ThreadPoolExecutor(max_workers=2,thread_name_prefix='mcm')
def protect_team():
    cfg=current_app.config
    if request.method=='POST':
        if request.headers.get('Origin')!=cfg['TEAM_ORIGIN'] or request.headers.get('X-MCM')!='local':abort(403)
    if request.endpoint=='run' and request.view_args.get('op')=='problem':abort(404)
    if request.endpoint in ('home','static_item','health'):return
    # Only history and new tasks initiate a visitor cookie. The concurrent
    # catalog request must not overwrite the ID returned by the history request.
    visitor=None
    try:
        visitor=cfg['VISITOR_SIGNER'].loads(request.cookies.get(COOKIE,''),max_age=30*86400)
    except BadData:
        pass
    if visitor is None:
        visitor=secrets.token_hex(24)
        if request.endpoint in ('history_page','run'):
            g.new_visitor=visitor
    g.user=visitor
    g.job_root=DATA/'visitors'/visitor
    if request.endpoint in ('files','article') and request.view_args:
        name=request.view_args['name']
        if name.lower().startswith(('library/cache/','corpus/data/','corpus/text/')):abort(404)
        if name.lower().startswith('corpus/raw/'):
            if request.endpoint!='files' or name[11:] not in preview_files():abort(404)
    if request.method=='POST' and request.endpoint in ('run','expression_interpret'):
        return enqueue()

def execute(app,uri,mime,body,user,root):
    try:
        with app.test_request_context(uri,method='POST',content_type=mime,data=body):
            g.job_root=root;g.user=user
            response=app.make_response(app.dispatch_request())
            return response.get_data(),response.status_code
    except Exception as exc:
        from werkzeug.exceptions import HTTPException
        if isinstance(exc,HTTPException):return b'{"error":"Invalid request"}',exc.code
        if isinstance(exc,(ValueError,KeyError,TypeError)):
            return json.dumps({'error':str(exc)[:210]}).encode(),400
        app.logger.exception('Team task failed')
        return json.dumps({'error':'任务未完成，请检查输入或后台配置。'}).encode(),500

def cleanup():
    now=time.time()
    for key,(owner,when,future) in list(pending.items()):
        if future.done() and now-when>1800:pending.pop(key)
def enqueue():
    app=current_app._get_current_object()
    body=request.get_data(cache=False)
    key=secrets.token_urlsafe(20)
    with mutex:
        cleanup()
        if len(pending)>=12:return jsonify(error='任务较多，请稍后再试。'),429
        pending[key]=(g.job_root,time.time(),workers.submit(execute,app,request.path,request.content_type,body,g.user,g.job_root))
    return jsonify(ticket=key),202

def preview_files():
    if not current_app.config.get('LOCAL_PREVIEW') or request.remote_addr not in ('127.0.0.1','::1'):
        return set()
    from app.ranking import cases
    return {f for c in cases() for f in [c.get('file'),*c.get('attachments',[])]
            if f and Path(f).name==f and Path(f).suffix.lower() in ('.pdf','.zip','.xlsx','.csv','.tsv')}

def configure(app,origin,preview=False):
    app.config['LOCAL_PREVIEW']=preview
    host=urlsplit(origin)
    if not preview and (host.scheme!='https' or host.path or not host.hostname):raise ValueError('TEAM_ORIGIN 需要填写前端 HTTPS 站点地址，不带末尾斜线')
    DATA.mkdir(exist_ok=True)
    key=DATA/'visitor.key'
    if not key.exists():
        with key.open('xb') as f:f.write(secrets.token_bytes(32))
    app.config['VISITOR_SIGNER']=URLSafeTimedSerializer(key.read_bytes(),salt='mcm-visit')

    if not preview:
        from app import ai
        ai.configure_cloud()
    app.config.update(TEAM_MODE=True,TEAM_ORIGIN=origin,TRUSTED_HOSTS=[host.hostname] if preview else [host.hostname,os.environ['TEAM_API_HOST']])
    app.config['SERVER_NAME']=host.netloc
    @app.get('/health')
    def health():return jsonify(ok=True)
    @app.get('/api/team/tasks/<key>')
    def result(key):
        with mutex:
            item=pending.get(key)
            if not item or item[0]!=g.job_root:abort(404)
            if not item[2].done():return jsonify(ticket=key),202
            pending.pop(key)
        data,status=item[2].result()
        return app.response_class(data,status=status,mimetype='application/json')
    app.view_functions['home']=lambda:send_file(ROOT/'dist/index.html')
    @app.after_request
    def no_cache(resp):
        if hasattr(g,'new_visitor'):
            resp.set_cookie(COOKIE,app.config['VISITOR_SIGNER'].dumps(g.new_visitor),
                            httponly=True,secure=not preview,samesite='Lax',max_age=30*86400,path='/')
        resp.headers['Netlify-CDN-Cache-Control']='no-store'
        resp.headers['Vary']='Cookie'
        return resp
    return app
