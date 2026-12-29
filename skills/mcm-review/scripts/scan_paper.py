"""Portable, read-only paper locator. Stdlib for text, TeX and DOCX. Optional PDF reader.
It labels candidate evidence, not quality or truth. Imported by the comparison script as well.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile

SECTION = {
    "contents": ("目录", r"(table of )?contents?|目录"),
    "summary": ("摘要", r"abstract|summary( sheet)?|摘要"),
    "problem": ("问题与目标", r"introduction|background|restate|our (work|approach)|problem (analysis|description|statement)|问题重述|研究目标|引言"),
    "assume": ("建模假设", r"assumption|hypotheses|假设"),
    "notation": ("符号", r"notation|symbols?|nomenclature|符号"),
    "data": ("数据与参数", r"data |dataset|parameters?|calibration|数据|参数"),
    "sensitive": ("敏感性", r"sensitiv|robustness|敏感|灵敏|稳健|鲁棒"),
    "validate": ("验证评价", r"validat|error analysis|testing|model (evaluation|check)|verification|检验|验证|误差"),
    "limits": ("局限", r"strength|weakness|limitations?|further work|优缺点|局限|不足"),
    "recommend": ("结论", r"recommend|conclusion|discussion|结论|建议"),
    "memo": ("备忘录", r"memorandum|memo\b|letter to|备忘录|致.*信"),
    "back": ("文献、附录或披露", r"^references?\b|bibliography|appendi(x|ces)|use of ai|ai (usage|use) report|参考文献|附录|AI 使用"),
    "model": ("模型与求解", r"model|method|approach|solution|optimiza|results?|algorithm|simulation|模型|求解|结果|算法"),
}
SIGNS = {
    "goal": ("交付目标", r"\b(our (aim|goal|objective)|we (aim|seek|need) to|we are asked|our task)\b|任务是|目标是|要求我们"),
    "assumption": ("设定前提", r"\b(assum(?:e|ing)|is assumed|assumption \d)\b|假定|假设"),
    "rationale": ("解释依据", r"\b(since|because|justification|based on|to simplify|for simplicity|reasonable given)\b|因为|理由|考虑到|基于"),
    "source": ("参数出处", r"\b(data (obtained |collected )?from|provided data|estimated (from|using)|calibrat\w+|parameter values?|according to)\b|数据来自|参数来源|标定|校准"),
    "mechanism": ("建模操作", r"\b(we (define|construct|fit|build|formulate|estimate|derive|adopt|develop|model|simulate)|subject to|objective function)\b|我们(构建|建立|模拟|定义|采用)|约束条件|目标函数"),
    "bridge": ("输出传递", r"\b(previous (model|section|task|part|results?)|as (an? |the )?input|outputs? of|results? (from|of) (model|task|part|problem))\b|上一问|前一问|作为.*输入|基于上述"),
    "compare": ("对照基线", r"\b(baseline|benchmark|compared (with|to)|versus|outperform\w*|relative to)\b|基准|对照|优于|相比"),
    "test": ("独立检验", r"\b(hold[ -]?out|held[ -]out|test set|test data|cross[ -]validation|backtest\w*|out[ -]of[ -]sample|unseen|rolling origin)\b|留出|测试集|交叉验证|回测"),
    "metric": ("评价指标", r"\b(MAE|RMSE|MAPE|precision|accuracy|F1|AUC|recall|relative errors?|mean absolute errors?|mean squared errors?|Brier scores?|log loss|CRPS|SMAPE|ROC[- ]AUC)\b|准确率|布里尔评分|相对误差|均方根"),
    "uncertainty": ("波动与区间", r"\b(confidence (level|interval)|prediction interval|credible interval|bootstrap (?:confidence )?interval|(?:[0-9]+(?:\.[0-9]+)?)\s*%\s*(?:bootstrap )?interval|standard error|quantile|percentile|interquartile)\w*\b|预测区间|置信区间|自助法区间|分位数"),
    "change": ("扰动设计", r"\b(vary|varied|varying|perturb\w*|sensitivity to|increas\w* by|decreas\w* by)\b|变化范围|改变参数|扰动|提高了|降低了"),
    "figure": ("图表定位", r"\b(fig(?:ure)?s?\.?|tables?)\s*\d|\\(?:auto)?ref\{[^}]+\}|[图表]\s*\d"),
    "bound": ("限制范围", r"\b(only if|may not|limited (by|to)|cannot|do(?:es)? not (?:establish|demonstrate|prove|imply)|fail\w* to|does not (consider|account)|restricted to|under (the |these )?(assumptions?|conditions?))\b|不适用|未考虑|仅适用|仅限|局限于"),
    "action": ("建议行动", r"\b(we (recommend|suggest|advise|propose)|should|our recommendation)\b|建议|应当|推荐"),
    "number": ("带量纲或比例的结果", r"(?:[$€]\s*[\d.]+|\d(?:[.,]\d+)?\s*(?:%|km\b|hours?\b|days?\b|kg\b|usd\b|million\b|minutes?\b|万元|小时|分钟|千米))"),
}
PAIRS = [
    ("assumption","rationale","前提能否由观测、文献或简化代价支撑"),
    ("source","mechanism","估计得到的量是否原样进入方程，单位和下标是否一致"),
    ("mechanism","bridge","上一步输出怎样转成下一问输入，误差是否随之传递"),
    ("test","metric","评价指标是否真在预留样本上计算"),
    ("compare","metric","双方使用的样本、预算、单位和误差方向是否一致"),
    ("change","action","扰动是否导致推荐方案改变"),
    ("number","bound","结论是否交代时段、人群和失效条件"),
]
TAG = {k:re.compile(r,re.I) for k,(_,r) in SIGNS.items()}
TEAM = re.compile(r'(?i)^team\s*(control\s*)?(number\s*)?#?\s*(\d+)(?:\s+page.*)?$')
TASK = re.compile(r'(?i)\b(?:problem|question|part|task|model)\s*#?\s*(\d+|[ivx]+)\b|第?\s*([一二三四五六七八九\d]+)\s*问|问题\s*([一二三四五六七八九\d]+)')
TEX = re.compile(r'\\(?:chapter|(?:sub)*section)\*?\{([^{}]+)\}|\\begin\{(abstract|thebibliography)\}')
TOC = re.compile(r'(?i)^(?:table of )?contents?\s*$|^目录$')
REFER = re.compile(r'(?i)^\s*(?:page\s+)?\d+\s*(?:of|/)\s*\d+\s*$')


def read_units(path):
    """Yield (page or source unit, line, content). Physical page numbers only for PDFs."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        try:
            import pymupdf
        except ImportError:
            try:
                from pypdf import PdfReader
            except ImportError:
                raise ValueError("PDF 需 PyMuPDF 或 pypdf，也可使用已核验文字层的 UTF-8 文件。")
            pages = [p.extract_text() or '' for p in PdfReader(path).pages]
        else:
            with pymupdf.open(path) as doc:
                if doc.needs_pass:
                    raise ValueError("加密 PDF 无法阅读。请提供可访问的文字。")
                pages = [p.get_text(sort=True) for p in doc]
        for page, text in enumerate(pages,1):
            for i, row in enumerate(text.splitlines() or [''],1):
                yield page,i,row
    elif suffix == '.docx':
        with ZipFile(path) as z:
            part='word/document.xml'
            if z.getinfo(part).file_size>64*1024*1024:
                raise ValueError('DOCX 正文过大，请提供相关章节文本。')
            root=ElementTree.fromstring(z.read(part))
            ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            for i, para in enumerate(root.iter(ns+'p'),1):
                style=para.find('./'+ns+'pPr/'+ns+'pStyle')
                name=style.get(ns+'val','') if style is not None else ''
                prefix='# ' if re.match(r'Heading|标题',name,re.I) else ''
                yield i,i,prefix+''.join(t.text or '' for t in para.iter(ns+'t'))
    elif suffix in {'.tex','.md','.txt','.markdown'}:
        for i,line in enumerate(path.read_text('utf-8-sig').splitlines(),1):
            if suffix=='.tex':
                line=re.split(r'(?<!\\)%',line,1)[0]
            yield i,i,line
    else:
        raise ValueError(f'{suffix} 不受支持。可转换为 UTF-8 .txt 或 .md。')


def heading(text):
    tex=TEX.search(text)
    if tex:
        text=tex.group(1) or ('References' if tex.group(2)=='thebibliography' else 'Abstract')
    strong=text.startswith('#') or bool(tex)
    text=text.strip('# *\t')
    if not text or len(text)>115 or re.search(r'(?:\.\s*){3,}\d*$',text):
        return None
    label=re.sub(r'^(?:\d+(?:\.\d+)*|[ivx]+)[.)]?\s+', '', text,flags=re.I)
    if not strong and (label.endswith(('.', '。', ',', ';')) or len(label.split())>10):
        return None
    for key,(_,pattern) in SECTION.items():
        if re.search(pattern,label,re.I) and (strong or label!=text or len(label.split())<6):
            return key
    return 'other' if strong or (label!=text and re.match(r'[A-Z一-鿿]',label)) else None


def locate(path):
    suffix=path.suffix.lower()
    unit='PDF 页' if suffix=='.pdf' else 'DOCX 段' if suffix=='.docx' else '行'
    units=list(read_units(path))
    char_count=defaultdict(int)
    for u,_,s in units:
        char_count[u]+=len(re.findall(r'[A-Za-z一-鿿]',s))
    thin=[u for u,n in char_count.items() if n<40] if suffix=='.pdf' else []
    if not units or sum(char_count.values())<8 or (thin and len(thin)==len(char_count)):
        raise ValueError(path.name+' 无足够文字层，先人工核读或 OCR，不能推断缺少章节。')
    entries=[]
    profile={'source':path.name,'unit':unit,'length':max(char_count),'sparse':thin,
             'fingerprint':hashlib.sha256(path.read_bytes()).hexdigest(),
             'headings':[],'signals':defaultdict(list),'pairs':[],'team':'','tasks':{}}
    stop=False
    current='unknown'
    toc_page=None
    tasks=defaultdict(list)
    for u,i,raw in units:
        text=' '.join(unicodedata.normalize('NFKC',raw).split())
        if not text: continue
        loc=f'p.{u}/L{i}' if suffix=='.pdf' else ('¶' if suffix=='.docx' else 'L')+str(u)
        team=TEAM.match(text)
        if team:
            profile['team']=team.group(3)
            continue
        if REFER.match(text) or u in thin: continue
        if suffix=='.pdf' and TOC.match(text) and u<=5:toc_page=u
        if u==toc_page or re.search(r'(?:\.\s*){3,}\d+$',text): continue
        if stop: continue
        key=heading(text)
        if key:
            current=key
            profile['headings'].append([key,loc,u])
            if key=='back':
                stop=True
                continue
            if key=='contents':continue
        for t in TASK.finditer(text):
            tasks[t.group(0)].append(loc)
        if key and not TEX.search(text):continue
        if key:
            text=TEX.sub(' ',text).strip()
            if not text:continue
        evidence=[k for k,rx in TAG.items() if rx.search(text)]
        idx=len(entries)
        for k in evidence:profile['signals'][k].append(loc)
        entries.append({'idx':idx,'loc':loc,'unit':u,'section':current,'text':text,'signs':evidence})
    profile['tasks']=dict(tasks)
    for a,b,reason in PAIRS:
        starts=[r for r in entries if a in r['signs']]
        ends=[r for r in entries if b in r['signs']]
        best=None
        for x in starts:
            y=next((q for q in ends if q['idx']>=x['idx']),None)
            if y and (best is None or y['idx']-x['idx']<best[0]):
                best=(y['idx']-x['idx'],x,y)
        if best:
            dist,x,y=best
            profile['pairs'].append({'from':a,'to':b,'at':[x['loc'],y['loc']],'gap':dist,'check':reason})
    if not entries:raise ValueError(path.name+' 无可检查的正文，请核对目录和正文分界。')
    return profile,entries


def display(k):
    return SECTION.get(k,('其他标题',''))[0]


def outline(p):
    out=['## '+p['source'], f"定位单位为{p['unit']}。共 {p['length']} 个单位。"]
    if p['sparse']:out.append('文字稀少、未参与判断的页码：'+str(p['sparse']))
    out+=['### 标题与跨度估计','按相邻可见标题的起始位置计算。同页标题共用区间，标题漏检会拉长区间。']
    starts=defaultdict(list)
    for k,loc,u in p['headings']:starts[u].append(f'{display(k)} {loc}')
    ordered=sorted(starts)
    if not ordered:out.append('未发现可靠标题，需人工定位。')
    for j,u in enumerate(ordered):
        end=ordered[j+1]-1 if j+1<len(ordered) else p['length']
        out.append(f"- {' / '.join(starts[u])} · {u}–{end} {p['unit']}")
    out+=['### 跨问锚点']+[f"- {t} · {', '.join(v[:5])}" for t,v in p['tasks'].items()]
    out+=['### 待核对的证据位置']
    for k,arr in p['signals'].items():
        out.append(f"- {SIGNS[k][0]} · {', '.join(arr[:8])}（{len(arr)} 处定位）")
    out+=['### 最近的同向线索组合']
    for pair in p['pairs']:
        out.append(f"- {' → '.join(pair['at'])} · {pair['check']}？")
    return '\n'.join(out)


def write(output,stem,data,body):
    output=Path(output)
    output.mkdir(exist_ok=True,parents=True)
    pair=[output/(stem+s) for s in ('.json','.md')]
    if any(p.exists() for p in pair):raise ValueError("输出已存在，请指定新的 --out 目录，保留原报告。")
    pair[0].write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    pair[1].write_text(body+'\n',encoding='utf8')


def main():
    parser=argparse.ArgumentParser(description="定位标题、论证线索和正文证据，不复刻原文。")
    parser.add_argument('papers',type=Path,nargs='+')
    parser.add_argument('--out',required=True,type=Path)
    args=parser.parse_args()
    try:
        results=[]; errors=[];seen=set()
        for path in args.papers:
            try:p,_=locate(path)
            except Exception as ex:
                errors.append(f"{path.name} · {ex}");continue
            if p['fingerprint'] in seen:
                errors.append(path.name+' 与其他样本字节相同，已去重。');continue
            seen.add(p['fingerprint'])
            results.append(p)
        if not results:raise ValueError('，'.join(errors))
        text=['# 结构定位底稿','关键词命中和位置相邻均需人工核实。只标记 PDF 物理页，行号指提取后的页内行。附录、参考文献与披露以首个可识别标题为截止点。']
        text.extend(outline(p) for p in results)
        if errors:text+=['## 未分析材料',*errors]
        write(args.out,'anatomy',{'schema':'mcm-anatomy-1','papers':results,'warnings':errors},'\n\n'.join(text))
        print(f'{len(results)} 份可读，{len(errors)} 份跳过。{args.out}')
    except Exception as ex:parser.error(str(ex))


if __name__=='__main__':main()
