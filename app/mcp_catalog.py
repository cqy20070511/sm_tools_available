"""Shared read-only catalog and per-request, local-only workbench packages."""
from __future__ import annotations

import base64
import json
import mimetypes
import re
import tempfile
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

from app import mcp_skills as skills

ROOT = skills.ROOT
LOCAL = ROOT/'.mcp-local'
MAX_BYTES = 400 * 1024**2
CHUNK = 24000
HINTS = {
    'mcm-review':'对照优秀论文 论文比对 结构差异 对照获奖稿 比较论文 修改建议 审稿 修订版 摘要改进',
    'abstract':'摘要润色 摘要改写 润色摘要 写摘要 总结摘要 英文摘要',
    'mcm-edit':'润色修改 英文改写 核对数字 语言优化 摘要润色 英文润色 英文修改 英语地道 修改英语 学术表达 保真 降低语气 英文校对 语法 proofreading',
    'mcm-layout':'格式检查 排版检查 页面页眉 字号 匿名 版式 检查PDF 交卷',
    'mcm-acceptance':'验收成果 核查模型 检验代码 重算复算 查错 检查结果 独立复核 rmse 样本泄漏',
    'mcm-results':'数据清洗 数据分析 分组 实验数据 时间序列预测 回测 数据泄漏 基线 误差',
    'mcm-problem':'赛题分析 读题 题面分析 分工 附件 逐问拆题',
    'mcm-selection':'算法选择 模型比较 算法知识网络 方法选择 怎么建模',
    'mcm-modeling':'论文公式 推导 复现 算法实现 原理 算法解析',
    'mcm-figures':'美化 科研绘图 配色 图表 生图 作图 配图 画图 收敛图',
    'mcm-expressions':'中英翻译 口语化 换成英文 地道英语 英文表达 怎么说',
    'mcm-anatomy':'优秀论文结构拆解 获奖论文写法 各问衔接',
    'mcm-disclosure':'AI使用报告 披露 模型使用声明 引用AI',
    'mcm-handoff':'任务组装器 研究档案 版本交接',
    'mcm-sources':'检索文献 数据来源 引用核查 参考文献是否真实 引用来源 DOI 文献查证',
    'statsmodels':'时间序列预测 arima 季节性 趋势 回测',
    'aeon':'时间序列预测 回测 分类',
    'scikit-learn':'随机森林 交叉验证 分类 回归 机器学习',
    'experimental-rigor':'验证 训练集 测试集 泄漏 回测',
}


def compact(s):
    return re.sub(r'[\s_·/-]+','',unicodedata.normalize('NFKC',str(s)).casefold())


@lru_cache(maxsize=1)
def catalog():
    from app import mcp_study, mcp_figures
    items = {**skills.records(), **mcp_study.records(), **mcp_figures.records()}
    return items


@lru_cache(maxsize=1)
def figure_names():
    return {r['skill_name']:k for k,r in catalog().items() if r.get('skill_name')}


def canonical(item_id):
    key=item_id.strip()
    if key in catalog():return key
    if key in figure_names():return figure_names()[key]
    if key.startswith('git:'):key=key[4:]
    if key.startswith('doc:') and key.endswith('/SKILL.md'):
        key=key.split('/')[-2]
    if 'skill:'+key in skills.records():return 'skill:'+key
    raise ValueError('未找到条目。请用 mcm_search 返回的完整 id。')


def overview():
    items=catalog()
    return dict(total=len(items),kinds=dict(Counter(r['kind'] for r in items.values())),
                skills=dict(Counter(r['origin'] for r in skills.records().values())),
                instructions='用 mcm_search 查编号，mcm_inspect 看配套文件，mcm_use_skill 读指令，mcm_prepare 取得实际目录。工具仅作用于当前电脑。')


@lru_cache(maxsize=1)
def index():
    return [(key, r['kind'], compact(r['title']), compact(r.get('keywords','')),
             compact(r['summary']), compact(HINTS.get(key.removeprefix('skill:'),'')))
            for key,r in catalog().items()]


def terms(query):
    # Keep full phrases as strong signals and use overlapping CJK terms as a fallback.
    words=set(re.findall(r'[a-z0-9]+(?:[._-][a-z0-9]+)*|[\u3400-\u9fff]+',
                         unicodedata.normalize('NFKC',query).casefold()))
    bits={word[i:i+2] for word in words if len(word)>2 and word[0]>'\u3400'
          for i in range(len(word)-1)}
    return {compact(w) for w in words}, bits-{'帮我','一下','一个','如何','怎么','我的','以及','工作','作台'}


CATEGORY_NAMES = {
    'paper': ('优秀论文','获奖论文','获奖稿','论文库'),
    'reading': ('论文精读','精读笔记','获奖论文','优秀论文'),
    'method': ('算法解析','算法讲义','建模算法'),
    'case': ('历年真题','历年赛题','真题'),
    'figure': ('科研绘图','科研生图','绘图样例'),
    'winner': ('获奖论文插图','获奖论文配图','获奖插图'),
    'skill': ('技能中心','skill中心','工作台技能'),
}


def search(query='',kind='',origin='',limit=10,offset=0):
    if not 1<=limit<=50 or not 0<=offset or len(query)>240:
        raise ValueError('查询最多 240 字，limit 取 1–50，offset 从 0 起。')
    if origin not in ('','github','workbench'):raise ValueError('来源限 github 或 workbench。')
    if origin and kind not in ('','skill'):raise ValueError('origin 仅用于通用 Skill。查询其他资料时请省略。')
    query=unicodedata.normalize('NFKC',query).strip()
    exact_id=query.casefold()
    if not kind and not origin:
        kind=next((k for k,names in CATEGORY_NAMES.items() if query.casefold() in names),'')
        if not kind and re.search('(?:获奖|优秀)论文(?:有哪些|有吗|推荐)?[？?]?$',query) and re.search('查|找|有|搜|哪些|推荐',query):
            kind='paper'
    # Treat “2025 年 C 题” as one identifier. A standalone “C” matches most English abstracts.
    year_problem=re.search(r'(?<![0-9])((?:19|20)\d\d)[ 年-]*([A-FYZ])(?![A-Z])\s*题?',query,re.I)
    if year_problem and kind in ('paper','reading','winner','case','other'):
        code=year_problem[1]+year_problem[2].upper()
        query=query[:year_problem.start()]+' '+code+' '+query[year_problem.end():]
        query=query.strip()
    else:
        code=None
    if kind and kind not in overview()['kinds']:
        if kind=='winner':
            return dict(total=0,offset=offset,next_offset=None,items=[],notice='本机未安装获奖插图库，仍可查询 paper 页码或 figure 样例。')
        raise ValueError('未知类型，见 mcm_overview。')
    for term in CATEGORY_NAMES.get(kind,()):
        query=re.sub(term,' ',query,flags=re.I).strip()
    q=compact(query)
    words,bits=terms(query)
    hits=[]
    for key,group,title,tags,desc,hint in index():
        if kind and group!=kind:continue
        row=catalog()[key]
        if origin and origin!=row.get('origin'):continue
        if code and code.lower() not in title:continue
        score=0
        if query:
            ident=key.casefold()
            if ident==exact_id or exact_id==ident.partition(':')[2]:
                score=1500
            elif title==q:score=1200
            else:
                hay=title+' '+tags+' '+hint+' '+desc+' '+ident
                if q and q in hay:score+=320 if q in title else 210 if q in hint else 120
                score+=sum(34 if w in title else 24 if w in hint else 15 if w in hay else 0 for w in words)
                score+=sum(8 if b in title else 6 if b in hint else 3 if b in hay else 0 for b in bits)
                if group=='skill':
                    phrases=HINTS.get(key.removeprefix('skill:'),'').split()
                    score+=max((8*len(p) for p in phrases if len(p)>=3 and p.casefold() in q),default=0)
                    doc=skills.searchable()[key]
                    score+=sum(3 for word in words if len(word)>1 and word in doc)
                    if score>0:score+=5
                if not score:continue
        hits.append((score,key))
    hits.sort(key=lambda hit:-hit[0])
    results=[]
    for _,key in hits[offset:offset+limit]:
        r=catalog()[key]
        results.append({k:(v[:220] if isinstance(v,str) else v)
                        for k,v in r.items() if k in ('id','title','summary','kind','origin','group','file_count','link_only')})
    end=offset+len(results)
    return dict(total=len(hits),offset=offset,next_offset=end if end<len(hits) else None,items=results)


def checked_name(name):
    invalid = ('con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10)))
    if any(p in ('','.','..') or p.endswith((' ','.')) or p.partition('.')[0].lower() in invalid
           or re.search(r'[\\:*?"<>|\x00-\x1f]',p) for p in name.split('/')):
        raise ValueError('资料包路径异常')
    return name


def assets(key):
    from app import mcp_study, mcp_figures
    kind=catalog()[key]['kind']
    module=(skills if kind=='skill' else mcp_figures if kind in ('figure','winner') else mcp_study)
    result={}
    for path,value in module.files(key).items():
        checked_name(path)
        if isinstance(value,Path) and (not value.is_relative_to(ROOT) or value.resolve(strict=True)!=value or not value.is_file()):
            raise ValueError('资料不在许可目录内')
        result[path]=value
    if not result:raise ValueError('该条目没有已安装的文件')
    return result


def original(value):
    from app import mcp_study
    if not isinstance(value, Path):
        return False
    if value.is_relative_to(ROOT/'library/output/figure-study/figures') and value.name in ('SKILL.md','SOURCE.txt'):
        return False
    return mcp_study.is_private(value)


def length(value):
    return value.stat().st_size if isinstance(value,Path) else len(value)


def describe(item_id):
    key=canonical(item_id)
    files=assets(key)
    meta={k:v for k,v in catalog()[key].items() if k!='keywords'}
    meta['files']=[dict(path=k,bytes=length(v),original=original(v)) for k,v in files.items()]
    meta['entry']=meta.get('entry') or next((k for k in ('SKILL.md','README.md','record.json') if k in files),next(iter(files)))
    return meta


def locate(key, filename, allow_originals=False):
    group=assets(key)
    if not filename:filename=describe(key)['entry']
    if key.startswith('skill:'):filename=skills.file_path(key,filename)
    if filename not in group:raise ValueError('文件未在该条目中登记。请先调用 mcm_inspect。')
    value=group[filename]
    if original(value) and not allow_originals:raise ValueError('该文件是本机原件。用户明确选择后使用 include_originals=true。')
    return filename,value


def read(item_id,filename='',offset=0,limit=12000,include_originals=False,binary=False):
    if offset<0 or not 1<=limit<=CHUNK:raise ValueError('offset 从 0 起，limit 为 1 到 24000。')
    key=canonical(item_id)
    path,value=locate(key,filename,include_originals)
    n=length(value)
    meta=dict(id=key,path=path,bytes=n,mime=mimetypes.guess_type(path)[0] or 'application/octet-stream')
    if binary:
        if isinstance(value,Path):
            with value.open('rb') as f:
                f.seek(min(offset,n))
                chunk=f.read(limit)
        else:chunk=value[offset:offset+limit]
        return dict(meta,encoding='base64',offset=offset,
                    next_offset=offset+len(chunk) if offset+len(chunk)<n else None,
                    content=base64.b64encode(chunk).decode('ascii'))
    if n>12*1024**2 or path.lower().endswith(('.pdf','.png','.jpg','.jpeg','.zip','.docx','.xlsx','.webp')):
        return dict(meta,notice='文件为二进制或过大。调用 mcm_prepare 取本机文件，或用 binary=true 按字节读取。')
    try:
        body=(value.read_bytes() if isinstance(value,Path) else value).decode('utf-8-sig')
    except UnicodeDecodeError:
        return dict(meta,notice='非 UTF-8 文件。请用 mcm_prepare 或 binary=true。')
    end=min(len(body),offset+limit)
    return dict(meta,encoding='utf-8',offset=offset,total_chars=len(body),next_offset=end if end<len(body) else None,
                content=body[offset:end])


def local_folder(name):
    if name not in ('packs','inputs','tmp'):raise ValueError('未知工作区')
    folder=LOCAL/name
    if folder.resolve()!=folder:raise ValueError('工作区不可使用重定向路径。')
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    return folder


def prepare(ids,goal='',include_originals=False):
    if not 1<=len(ids)<=80 or len(goal)>5000:
        raise ValueError('单包选择 1–80 个条目，任务说明不超过 5000 字。')
    keys=list(dict.fromkeys(canonical(k) for k in ids))
    steps,output,excluded=[],{},[]
    size=0
    for i,key in enumerate(keys,1):
        r=catalog()[key]
        files=assets(key)
        packaged=[]
        prefix='skills/' if r['kind']=='skill' else f'materials/{i:03}/'
        for name,source in files.items():
            if original(source) and not include_originals:
                excluded.append(dict(id=key,file=name))
                continue
            dest=prefix+name
            if dest in output and output[dest]!=source:raise ValueError('同名资料内容不一致，请拆包。')
            if dest not in output:
                size+=length(source)
                if size>MAX_BYTES:raise ValueError('资料合计超过 400 MiB，请分批取用。')
                output[dest]=source
            packaged.append(dest)
        entry=prefix+describe(key)['entry']
        if not packaged:raise ValueError('所有可用文件均为本机原件，请先核对授权范围。')
        if entry not in packaged:entry=packaged[0]
        steps.append(dict(id=key,title=r['title'],path=entry,files=packaged,source=r.get('source',''),
                          version=r.get('version'),check=r.get('verification')))
    guide=['# 工作台任务',goal.strip() or '用户另行提供实际问题与材料，按所需范围使用。','## 选用顺序']
    for i,s in enumerate(steps,1):
        guide.append(f"{i}. {s['title']} · `{s['path']}`"+(f"  验收要点　{s['check']}" if s['check'] else ''))
    guide+=['','## 使用说明','相对路径从对应 Skill 目录解析。仅执行本轮获授权的任务。示例不得代替用户数据。'
            '外部资料及脚本仅作候选，核对内容、许可和依赖。未授权时不要联网、安装依赖、发布或执行第三方脚本。'
            '保留原件，把结果另存到 results/。']
    if excluded:guide.append('未随包附上本机原件。见 manifest.json 中 excluded，不能声称已核对原文。')
    output['AGENTS.md']=('\n\n'.join(guide)+'\n').encode()
    manifest={'steps':steps,'excluded':excluded,'inputs':[],'missing':[],'files':list(output)}
    output['manifest.json']=json.dumps(manifest,ensure_ascii=False,indent=2).encode()
    parent=local_folder('packs')
    folder=Path(tempfile.mkdtemp(prefix='mcm-',dir=parent))
    try:
        for name,value in output.items():
            target=folder/checked_name(name)
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream:
                stream.write(value.read_bytes() if isinstance(value,Path) else value)
        (folder/'results').mkdir()
    except Exception:
        # Only roll back newly created output in this private, unique package.
        import shutil
        if folder.resolve()==folder and folder.parent==parent and folder.name.startswith('mcm-'):
            shutil.rmtree(folder)
        raise
    return dict(directory=str(folder),instructions=str(folder/'AGENTS.md'),manifest=str(folder/'manifest.json'),
                files=len(output),bytes=sum(length(v) for v in output.values()),originals_excluded=len(excluded),
                entries=[dict(id=s['id'],path=str(folder/s['path'])) for s in steps])
