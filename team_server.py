"""Separate public deployment. Never start the desktop app on a public interface."""
import os,argparse
from pathlib import Path
from waitress import serve
from app.server import app
from app.team import configure
from tools.build_team import build
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    port=8788 if args.preview else int(os.getenv('PORT','8080'))
    origin='http://127.0.0.1:8788' if args.preview else os.environ['TEAM_ORIGIN']
    build()
    configure(app,origin,args.preview)
    print('Netlify 工作台',origin,flush=True)
    serve(app,host='127.0.0.1' if args.preview else '0.0.0.0',port=port,threads=6,max_request_body_size=72*1024**2)
