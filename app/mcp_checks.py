"""Fixed local checks only. Never execute a caller-specified file, command or Skill."""
from __future__ import annotations

from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile

from app import mcp_catalog as lib

# This allowlist refers to the reviewed, built-in Python programs, not to user input.
TOOLS = {'review':'mcm-review/scripts/review.py', 'edit':'mcm-edit/scripts/check_edit.py',
         'layout':'mcm-layout/scripts/audit_pdf.py', 'verify':'mcm-acceptance/scripts/recheck.py',
         'expressions':'mcm-expressions/scripts/find.py'}


def execute(name: str, args: list[str], cwd: Path, report=None):
    tool=lib.ROOT/'skills'/TOOLS[name]
    if tool.resolve()!=tool or not tool.is_file():
        raise ValueError('未安装内置检查脚本。')
    # Prevent accidental drift between the checked-in scripts and the published instructions.
    key='skill:'+TOOLS[name].split('/')[0]
    for p in [tool]+([tool.parent/'scan_paper.py'] if name=='review' else []):
        if p.resolve()!=p or lib.skills.files(key)[p.relative_to(lib.ROOT/'skills').as_posix()]!=p.read_bytes().replace(b'\r\n',b'\n'):
            raise ValueError('内置检查脚本与发布版本不一致。请先复核脚本并更新 Skill 包。')
    env={k:v for k,v in os.environ.items() if k.upper() in {'SYSTEMROOT','WINDIR','LANG','LC_ALL','TEMP','TMP','TMPDIR','PATH'}}
    try:
        process=subprocess.run([sys.executable,'-E','-s','-B','-X','utf8',str(tool),*args],
                               stdin=subprocess.DEVNULL,capture_output=True,cwd=cwd,env=env,timeout=50,
                               creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except subprocess.TimeoutExpired:
        raise ValueError('核对超时，请缩小输入范围。') from None
    if process.returncode and not (name=='verify' and process.returncode==1 and process.stdout):
        err=process.stderr.decode('utf8','replace').strip().splitlines()
        message=(err[-1] if err else '脚本没有返回有效结果。').replace(str(cwd),'[本次目录]').replace(str(lib.ROOT),'[工作台]')
        raise ValueError(message[:350])
    raw=(cwd/report).read_bytes() if report else process.stdout
    data=json.loads(raw.decode('utf-8-sig'))
    return data


def document(path: Path, text: str, file: str, allowed: set, default='.txt'):
    if bool(text.strip())==bool(file):
        raise ValueError('请二选一，传入正文或 .mcp-local/inputs 下的单个文件名。')
    if file:
        name=lib.checked_name(file)
        if '/' in name or name.startswith('.') or Path(name).suffix.lower() not in allowed:
            raise ValueError('只接受 inputs 目录内支持的文件名。')
        src=lib.local_folder('inputs')/name
        if not src.is_file() or src.resolve()!=src or src.stat().st_nlink!=1:
            raise ValueError('输入文件不存在或不是普通文件。')
        if src.stat().st_size>32*1024**2:raise ValueError('输入超过 32 MiB。')
        return src
    if len(text)>250000 or '\0' in text:raise ValueError('文本过长或含空字符，请分批。')
    file_path=path.with_suffix(default)
    file_path.write_bytes(text.encode('utf8'))
    return file_path


def result(obj, name, offset=0, limit=16000):
    if not 0<=offset or not 100<=limit<=24000:raise ValueError('offset 从 0 起，limit 为 100 到 24000。')
    raw=json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)
    out=dict(check=name,notice='仅为程序可检验的证据。按对应 Skill 复核语义、范围与原文。')
    if not offset and len(raw)<=limit:
        return dict(out,result=obj)
    return dict(out,json_chunk=raw[offset:offset+limit],offset=offset,total_chars=len(raw),
                next_offset=offset+limit if offset+limit<len(raw) else None)


def check(name,*,offset=0,limit=16000,**kw):
    with tempfile.TemporaryDirectory(prefix='check-',dir=lib.local_folder('tmp')) as tmp:
        directory=Path(tmp)
        data=_check(name,directory,**kw)
        return result(data,name,offset,limit)


def _check(name,dir,*,text='',file='',candidate='',terms=(),task='',claims=(),split='',
           team='',problem='',ai_start=0,requirements='',peer_ids=(),peer_texts=(),demo=False,
           mode='frame',count=4,include_originals=False,full=False):
    if name=='expressions':
        if not text.strip() or len(text)>1000 or not 1<=count<=12:raise ValueError('短句限 1000 字，数量为 1–12。')
        return execute(name,['--mode',mode,'--limit',str(count),'--',text],dir)
    if name=='layout':
        if demo and file:raise ValueError('练习与真实稿件不能同时选。')
        if demo:
            pdf=dir/'demo.pdf'
            pdf.write_bytes(lib.skills.files('skill:mcm-layout')['mcm-layout/assets/demo.pdf'])
        else:
            pdf=document(dir/'original','',file,{'.pdf'})
        if team and (not team.isdigit() or len(team)>20):raise ValueError('控制号应当由数字组成。')
        if problem and problem.upper() not in list('ABCDEF'):raise ValueError('请提供 A 至 F 中的一个题号。')
        args=[str(pdf),'--team',team,'--problem',problem.upper()]
        if ai_start:args+=['--ai-start',str(ai_start)]
        data=execute(name,args,dir)
        return dict(data,practice=demo)
    if name=='edit':
        if len(terms)>40 or any(not s.strip() or len(s)>140 for s in terms):raise ValueError('术语不合法或过多。')
        src=document(dir/'original',text,'',set())
        dst=document(dir/'candidate',candidate,'',set())
        return execute(name,[str(src),str(dst)]+['--term='+s for s in terms],dir)
    if name=='verify':
        csv=document(dir/'data',text,file,{'.csv'},'.csv')
        if len(claims)>16 or any(len(c)>80 for c in claims):raise ValueError('声明过长或过多。')
        args=[task,str(csv)]+(['--split='+split] if split else [])+['--claim='+c for c in claims]
        return execute(name,args,dir)
    if name!='review':raise ValueError('仅支持工作台内置的检查项目。')
    if demo and any((text,file,candidate)):raise ValueError('练习与实际稿件不能合用。')
    if demo:
        examples=lib.skills.files('skill:mcm-review')
        text,candidate=[examples[f'mcm-review/assets/tennis-v{i}.txt'].decode('utf8') for i in (1,2)]
    draft=document(dir/'draft',text,file,{'.txt','.md','.tex','.docx','.pdf'})
    args=[str(draft),'--out','review']
    if requirements:args+=['--requirements',str(document(dir/'requirements',requirements,'',set()))]
    if candidate:args+=['--revised',str(document(dir/'revised',candidate,'',set()))]
    if len(peer_ids)+len(peer_texts)>4:raise ValueError('每次最多四篇参照。')
    for i,peer in enumerate(peer_texts):
        args+=['--peer',str(document(dir/f'peer{i}',peer,'',set()))]
    for key in dict.fromkeys(peer_ids):
        if not key.startswith('paper:'):raise ValueError('请提供 paper: 开头的论文编号。')
        bundle=lib.assets(lib.canonical(key))
        pdf=next((f for n,f in bundle.items() if n.lower().endswith('.pdf')),None)
        if not include_originals or not pdf:raise ValueError('对照全文需指定已安装原稿并明确选择 include_originals。仅定位请读取论文的 README.md。')
        args+=['--peer',str(pdf)]
    report=execute(name,args,dir,'review/review.json')
    if full:
        return dict(report,practice=demo)
    return dict(practice=demo, sample_count=len(report['samples']),
                flags=report['flags'], new_flags=report['new_flags'],
                comparison=(dir/'review/review.md').read_text('utf-8-sig'),
                more='需要所有样本、逐条依据或原始匹配时请传 full=true。')
