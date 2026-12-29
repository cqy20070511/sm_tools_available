"""Build the distributable local skills. Only files named in the release inventory are shipped."""
from pathlib import Path
import base64, gzip, json, re, hashlib, argparse

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'app/web'
LIST=ROOT/'skills/catalog.json'
EXT={'.pdf','.md','.csv','.py','.json','.jsonl','.txt','.tex','.tsv','.svg','.yaml','.toml','.yml','.js','.html'}
def encode(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode('utf-8')

def collect():
    definitions=json.loads(LIST.read_text('utf-8'))
    manifest=[]
    content={}
    for definition in definitions:
        info=definition.copy()
        folder=info.pop('path')
        home=ROOT/folder
        name=home.name
        if not re.fullmatch(r'mcm-[a-z0-9-]+',name) or name in content or folder not in {f'{k}/{name}' for k in ('skills','methods','figures')}:
            raise ValueError(folder)
        data={}
        lengths={}
        for key in info.pop('files'):
            f=(home/key).resolve()
            if (not f.is_relative_to(home.resolve()) or f.relative_to(home.resolve()).as_posix()!=key or
                any(part.startswith('.') for part in Path(key).parts) or f.suffix not in EXT or key in data):
                raise ValueError(key)
            raw=f.read_bytes()
            if f.suffix=='.pdf':
                if not raw.startswith(b'%PDF-'):raise ValueError(key)
                data[key]=base64.b64encode(raw).decode('ascii')
                lengths[key]=len(raw)
            else:
                data[key]=raw.decode('utf8').replace('\r\n','\n')
                lengths[key]=len(data[key].encode('utf8'))
        for prefix in ['SKILL.md','references/example.md','scripts/','assets/']:
            if not any(k.startswith(prefix) for k in data):
                raise ValueError(f'{name}: {prefix}')
        if not re.search('^name: '+re.escape(name)+'$',data['SKILL.md'],re.M):
            raise ValueError(name)
        for key,body in data.items():
            if not key.endswith('.md'):continue
            for uri in re.findall(r'\]\(([^) ]+)\)',body):
                if uri.startswith(('https:','http:','#','mailto:')):continue
                target=(home/key).parent/uri.split('#')[0]
                if target.resolve().relative_to(home.resolve()).as_posix() not in data:
                    raise ValueError(f'{name}/{key} missing {uri}')
        digest=hashlib.sha256(encode(data)).hexdigest()[:16]
        content[name]={'version':digest,'files':data}
        manifest.append(dict(info,id=name,folder=folder,repo='工作台内置',version=digest,
                        files=list(lengths.items()),count=len(data),
                        scripts=sum(k.endswith(('.py','.js')) and not k.endswith('__init__.py') for k in data)))
    return manifest,content

def build(check=False, *, output=WEB):
    manifest,content=collect()
    payload=base64.b64encode(gzip.compress(encode(content),compresslevel=9,mtime=0))
    expected={'workindex.js':b'const workSkills='+encode(manifest)+b';\n',
              'workpayload.js':b'"'+payload+b'";\n'}
    for name,data in expected.items():
        path=output/name
        if check:
            if name=='workindex.js':equal=path.read_bytes().replace(b'\r\n',b'\n')==data
            else:equal=json.loads(gzip.decompress(base64.b64decode(json.loads(path.read_text('ascii').strip().rstrip(';')))))==content
            if not equal:raise ValueError(f'{name} stale, run tools/build_workflows.py')
        elif not path.exists() or path.read_bytes()!=data:path.write_bytes(data)
    print('Portable skills',len(content),'files',sum(x['count'] for x in manifest),'payload',len(payload))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    build(ap.parse_args().check)
