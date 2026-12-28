"""Double-click launcher or python workbench.py --no-browser --port 8765."""
from __future__ import annotations
from pathlib import Path
import argparse,threading,webbrowser,os,sys
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--port',type=int,default=8765);ap.add_argument('--no-browser',action='store_true')
    cfg=ap.parse_args()
    from app.server import app
    from waitress import create_server
    import requests,hashlib
    host='127.0.0.1';srv=None
    for port in range(cfg.port,cfg.port+12):
        url=f'http://{host}:{port}/'
        try:srv=create_server(app,host=host,port=port,threads=6,max_request_body_size=72*1024**2,channel_timeout=650)
        except OSError:
            try:
                s=requests.Session();s.trust_env=False
                js=s.get(url+'api/ping',timeout=.9,allow_redirects=False).json()
                if js.get('root')==hashlib.sha256(str(ROOT).encode()).hexdigest()[:10]:
                    if not cfg.no_browser:webbrowser.open(url)
                    print('工作台已启动',url);return
            except Exception:pass
            continue
        break
    if not srv:raise RuntimeError('没有可用端口，请运行 workbench.py --port 其他端口。')
    print('美赛工作台  '+url+'\n仅监听本机，关闭此窗口或按 Ctrl+C 停止。',flush=True)
    if not cfg.no_browser:threading.Timer(.7,webbrowser.open,args=[url]).start()
    try:srv.run()
    except KeyboardInterrupt:pass
    finally:srv.close()
if __name__=='__main__':main()
