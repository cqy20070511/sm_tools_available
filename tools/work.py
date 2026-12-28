"""Local command line companion for the web workbench. Does not open a socket."""
from pathlib import Path
import os,sys,argparse,json,contextlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.server import app,LABELS

def main():
    parser=argparse.ArgumentParser(description='在本机运行一项美赛工作台分析，自动保存到工作记录。')
    parser.add_argument('operation',choices=tuple(LABELS))
    parser.add_argument('path',nargs='?',type=Path,help='原始输入文件')
    parser.add_argument('--key',help='problem 使用的历史原题，如 2025C')
    parser.add_argument('--question',help='review 逐问比对使用的历史题号')
    parser.add_argument('--problem',help='A 到 F 的题型')
    parser.add_argument('--options',type=Path,help='附加参数 JSON 文件，格式与 API 的 options 一致')
    parser.add_argument('--model',help='明确指定本机 Ollama 模型，默认不用生成模型')
    args=parser.parse_args()
    src=args.path.resolve() if args.path else None
    options=json.loads(args.options.read_text('utf-8-sig')) if args.options else {}
    if not isinstance(options,dict):parser.error('参数文件应是 JSON 对象。')
    options.pop('model',None)
    for key in ('key','question','problem','model'):
        if getattr(args,key):options[key]=getattr(args,key)
    if src and not src.is_file():parser.error('输入文件不存在。')
    os.chdir(ROOT)
    with app.test_client() as client,contextlib.ExitStack() as stack:
        data={}
        if src and args.operation in ('edit','illustrate'):
            options['text']=src.read_text('utf-8-sig')
        elif src:
            data['file']=(stack.enter_context(src.open('rb')),src.name)
        data['options']=json.dumps(options,ensure_ascii=False)
        r=client.post('/api/run/'+args.operation,data=data,headers={'X-MCM':'local'})
        if r.status_code!=200:parser.error((r.get_json(silent=True) or {}).get('error','运行失败。'))
        job=r.get_json()
        print(job['label'],job['title'])
        print((ROOT/'output'/job['id']).resolve())
        print('  '.join(f['name'] for f in job['files']))
if __name__=='__main__':main()
