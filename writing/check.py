"""Contest-specific preflight, separate from the descriptive peer comparison."""
from __future__ import annotations
import io,os,re,json,unicodedata,zipfile
from collections import Counter
from pathlib import Path
import pymupdf as fitz
from app.reading import read_document,ROOT
from library.compare import compare,compare_markdown,SECTIONS,ACTIONS
from library.features import analyze_pages,SECTION_RE
RULE='https://www.contest.comap.com/undergraduate/contests/mcm/instructions.html'
POLICY='https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf'
_NUM=r'(?:\d{1,2}(?:\.\d+)*[.)]?[ \t]+)?'
AI_TITLE=re.compile(r'^[ \t]*'+_NUM+r'Report\s+on\s+(?:the\s+)?Use\s+of\s+AI(?:\s+Tools)?[ \t]*[.:]?[ \t]*$',re.I|re.M)
AI_ALT=re.compile(r'^[ \t]*'+_NUM+r'(?:AI\s+(?:Use|Using|Usage)\s+Report|Report\s+of\s+AI\s+Use)[ \t]*[.:]?[ \t]*$',re.I|re.M)
RESUMED=re.compile(r'^[ \t]*'+_NUM+r'(?:references?|bibliography|works cited|reference list|appendi(?:x|ces)\b[^\n]{0,85}|conclusions?|solution|model development|sensitivity analysis|model validation|results and discussion|memorandum|letter to [^\n]{1,65})[ \t]*[.:]?[ \t]*$',re.I|re.M)
TOC=re.compile(r'(?im)^\s*(?:Table of )?Contents\s*$|[.·]{4,}\s*\d+')
TEAM=re.compile(r'(?i)(?:team(?:\s+control)?(?:\s+(?:no\.?|number))?|control\s+number)\s*[:#：\-\s]*([0-9]{5,10})\b')
PAGEN=re.compile(r'(?i)\bpage\s*(?:no\.?\s*)?(\d{1,3})\b(?:\s*(?:of|/)\s*(\d{1,3}))?')
SUGGEST=[
(r'\b(?:it is (?:worth noting|important to note) that|as we all know|there is no doubt that|needless to say)\b','删去引导语，直接给观测对象、方向和证据。'),
(r'\b(?:in today.s (?:rapidly|ever)|ever[- ]evolving landscape|delve into|a testament to|shed light on|plays? a (?:pivotal|crucial|vital) role|in the realm of)\b','把抽象修辞换成任务里的变量与作用机制。'),
(r'\b(?:very accurate|extremely effective|remarkable|highly effective|excellent performance|highly accurate|remarkably|perfectly|highly robust)\b','补基线、样本外指标与单位；证据不足就收窄结论。'),
(r'\b(?:proves? (?:that|the)|guarantees?|caused by|no uncertainty|always outperforms?)\b','确认推断强度。关联数据不能单独证明因果，有限情景不能保证所有条件。'),
(r'\bstatistically significant(?:ly)?\b','核对检验设计、效应量、区间与多重比较，勿把实际意义与统计显著混淆。'),
(r'\b(?:utiliz(?:e|ed|ing)|in order to|due to the fact that|a large number of|with the aim of)\b','检查能否用 use、to、because 或确切数量表达原意，保留专业术语。'),
(r'\b(?:as an ai language model|i cannot (?:access|provide)|certainly!|here is (?:a|the) revised)\b','疑似对话残留。对照原始记录改写论证，并如实记录 AI 用途。')]
def clean(s):
    return unicodedata.normalize('NFKC',s).replace('\u00ad','').replace('\u200b','').strip()
def identify(s):
    m=TEAM.search(s)
    return m[1] if m else None
def plain_tex(t):
    t=re.sub(r'(?m)(?<!\\)%.*$', '', t)
    t=re.sub(r'\\(?:sub)*section\*?\{([^{}]+)\}|\\chapter\*?\{([^{}]+)\}',lambda m:'\n'+(m[1] or m[2])+'\n',t)
    t=re.sub(r'\\begin\{(?:abstract|summary)\}', '\nSummary\n', t)
    t=re.sub(r'\\end\{(?:abstract|summary)\}', '\n', t)
    t=re.sub(r'\\(?:begin)\{thebibliography\}\{[^}]*\}|\\bibliography\{[^}]*\}','\nReferences\n',t)
    t=re.sub(r'\\(?:begin|end)\{[^}]+\}|\\(?:documentclass|usepackage)(?:\[[^\]]+\])?\{[^}]+\}', ' ',t)
    return t
def edit_notes(text):
    s=' '.join(text.split())
    result=[]
    for pat,note in SUGGEST:
        for m in list(re.finditer(pat,s,re.I))[:3]:
            result.append(dict(phrase=m.group(),context=s[max(0,m.start()-60):m.end()+82],advice=note))
    for line in re.split(r'(?<=[.!?])\s+(?=[A-Z])',s):
        if len(re.findall(r'\b[A-Za-z-]+\b',line))>=52 and len(result)<18:
            result.append(dict(phrase='长句',context=line[:170],advice='以一个结果或假设为主句。分开方法、结果与解释，并明确代词所指。'))
    return result[:18]
def get_layout(path):
    pages=[];meta={};bad=[];small=[];headers=[];attached=[]
    with fitz.open(path) as doc:
        if doc.needs_pass:raise ValueError('文稿加密，无法核对提交版。请提供无密码的 PDF。')
        if len(doc)>200 or not len(doc):raise ValueError('PDF 页数异常。请提供单篇论文。')
        if doc.metadata:meta={k:v for k,v in doc.metadata.items() if v and k in ('author','subject','keywords','title')}
        attached=doc.embfile_names()
        for n,p in enumerate(doc,1):
            text=clean(p.get_text())
            pages.append(text)
            if len(text)<55:bad.append(n)
            head=p.get_text(clip=fitz.Rect(0,0,p.rect.width,p.rect.height*(.225 if n==1 else .155)),sort=True)
            headers.append(clean(head))
            spans=[s for b in p.get_text('dict',flags=fitz.TEXTFLAGS_DICT&~fitz.TEXT_PRESERVE_IMAGES)['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
            small_spans=[s for s in spans if round(s['size'],2)<11.90 and len(re.sub(r'\W','',s['text']))>=2]
            if small_spans:
                sample=max(small_spans,key=lambda s:len(s['text']))
                small.append(dict(page=n,smallest=round(min(s['size'] for s in small_spans),2),n=len(small_spans),example=sample['text'][:70],size=round(sample['size'],2)))
    return dict(pages=pages,headers=headers,metadata=meta,sparse=bad,small=small,attachments=attached)
def _ai_location(pages,allow_first=False,pattern=AI_TITLE):
    """Find a standalone heading outside the contents. Preserve text on a shared page."""
    for n,p in enumerate(pages,1):
        if (n==1 and not allow_first) or (n>1 and TOC.search(p[:500]) and not allow_first):continue
        for hit in pattern.finditer(p):
            prefix=p[:hit.start()]
            after=p[hit.end():].strip()
            if after and re.fullmatch(r'\d{1,3}',after.splitlines()[0].strip()):continue
            if allow_first and TOC.search(prefix) and not re.search(r'[.!?]\s*$',prefix.strip()):continue
            # Only disregard a recognizable running header. A shared page still counts.
            prev=PAGEN.sub('',TEAM.sub('',prefix))
            prev=re.sub(r'(?m)^[ \t]*(?:\d{5,10}|\d{1,3}(?:\s*/\s*\d{1,3})?)[ \t]*$','',prev)
            shared=bool(re.search(r'\w',prev))
            return n,prefix,shared,'\n'.join([after,*pages[n:]]),hit.group().strip()
    return None
def ai_boundary(pages):
    hit=_ai_location(pages)
    return hit[0] if hit else None
def draft_features(text):
    headings={};capt={'figures':set(),'tables':set()}
    for ln in text.splitlines():
        t=re.sub(r'^[#*\s0-9.)\-_]+','',ln).strip('* \t')
        if not t or len(t)>110 or re.search(r'[.!?。]$',t):continue
        for k,pat in SECTION_RE.items():
            if pat.search(t):headings[k]=None
    for label,num in re.findall(r'(?im)^\s*(?:\*\*)?(Figure|Fig\.?|Table)\s+(\d+(?:[.-]\d+)*)',text):
        capt['tables' if label.lower()=='table' else 'figures'].add(num)
    return dict(sections=list(headings),section_pages=headings,methods=[],method_pages={},pages=None,summary_words=None,figures=len(capt['figures']) or None,tables=len(capt['tables']) or None)
def check(path=None,text='',filename='',problem='',team='',year=2027,used_ai='unknown',names='',ids=None,question='',content=True):
    path=Path(path) if path else None
    is_pdf=bool(path and path.suffix.lower()=='.pdf')
    filename=filename or (path.name if path else '')
    issues=[]
    def add(level,rule,message,pages=()):
        issues.append(dict(level=level,rule=rule,message=message,pages=list(pages)))
    if not (2000<=int(year)<=2099):raise ValueError('年份应为四位数字。')
    if team and not re.fullmatch(r'\d{5,10}',team):raise ValueError('控制号应仅含数字，请勿输入密码。')
    if problem and problem not in list('ABCDEFYZ'):raise ValueError('请核对题号。')
    if used_ai not in ('yes','no','unknown'):raise ValueError('AI 选项应为 yes、no 或 unknown。')
    if is_pdf:
        raw=get_layout(path);pages=raw['pages'];text='\f'.join(pages)
        if sum(len(s) for s in pages)<80:
            if content:raise ValueError('PDF 没有足够的可读取文字，无法可靠核验。请提供带文字层的终稿。')
            add('review','文本提取','PDF 可读取文字过少，只能检查文件和可见版式。请人工核查页眉、字号和 AI 报告边界。')
    else:
        raw=dict(small=[],sparse=[],metadata={})
        if path:
            text,warn=read_document(path)
            for m in warn:add('manual','源文件',m)
        if filename.lower().endswith('.tex'):text=plain_tex(text)
        text=clean(re.sub(r'(?m)^#{1,6}\s+','',text))
        pages=text.split('\f')
        add('manual','终稿','这是草稿预检。请另交单个最终 PDF 检查页数、页眉、字号、文件大小、文件名和第一页。')
    if len(text.strip())<15 and (content or not is_pdf):raise ValueError('请上传可读文稿，或粘贴要评阅的段落。')
    found_ai=None;shared=False;core=pages
    hit=_ai_location(pages,allow_first=not is_pdf)
    ai_marker=hit or _ai_location(pages,allow_first=not is_pdf,pattern=AI_ALT)
    if ai_marker:
        number,prefix,mixed,tail,title=ai_marker
        title_norm=re.sub(r'^\d+(?:\.\d+)*[.)]?\s+','',' '.join(title.split())).strip('.:').casefold()
        if title_norm!='report on use of ai':
            add('review','AI 标题','识别到近似报告标题，请对照当届官方标题 Report on Use of AI。',[number] if is_pdf else [])
        if not re.search(r'[A-Za-z]{2,}|[\u4e00-\u9fff]',PAGEN.sub('',TEAM.sub('',tail))):
            add('review','AI 记录内容','标题后未读到实际使用记录。请核对记录是否留空或仅以图片呈现。',[number] if is_pdf else [])
        if RESUMED.search(tail):
            add('review','报告边界','AI 报告后又出现疑似正文标题，请核对计页并将普通附录、文献放回前面。')
        elif hit or not is_pdf:
            core=pages[:number-1]+([prefix] if mixed else [])
            if is_pdf:
                found_ai=number;shared=mixed
                if shared:
                    add('review','AI 报告共页','识别到 AI 报告与前文共页，已将此页计入普通内容。建议另起一页以明确边界。',[number])
    body='\n'.join(core)
    actual_team=identify(' '.join(pages[0][:600].split()))
    fname=re.fullmatch(r'(\d{5,10})\.pdf',filename,re.I)
    team=team or actual_team or (fname[1] if fname else '')
    first=' '.join(pages[0][:700].split())
    prob=re.search(r'(?i)\bproblem\s+(?:chosen|selected)\s*[:\-]?\s*([A-FYZ])\b',first)
    if not prob:prob=re.search(r'(?m)^\s*([A-FYZ])\s*$',pages[0][:550])
    read_problem=prob[1].upper() if prob else ''
    if is_pdf:
        if path.stat().st_size>=25_000_000:add('error','文件大小','官方要求小于 25 MB，按十进制保守检查。请压缩后再次核对清晰度。')
        if not fname or team and fname[1]!=team:add('error','文件名','文件名须为实际队伍控制号加 .pdf。请检查扩展名和控制号一致性。')
        if not re.search(r'(?i)summary\s*sheet',first):add('review','第一页','未发现 Summary Sheet，请以官方摘要首页开启论文。',[1])
        if not read_problem:add('review','题号','没有可靠识别首页题号，请人工确认唯一题号。',[1])
        elif problem and read_problem!=problem.upper():add('error','题号','首页题号与所选题号不符。',[1])
        years=re.findall(r'\b20\d\d\b',first[:165])
        if years and str(year) not in years and 'summary sheet' in first.lower():add('review','年份',f'首页可能保留了 {years[0]}，目标为 {year}。',[1])
        if len(core)>25:add('review' if (ai_marker and not found_ai) or sum(map(len,pages))<80 else 'error','计页',f'按可定位的 AI 报告边界，普通内容约 {len(core)} 页。上限 25 页，含第一页、目录、参考、附录与特别交付物。')
        if not team:add('review','控制号','无法可靠识别控制号，请填入实际队号重检。')
        if team and actual_team and team!=actual_team:add('error','控制号','给定控制号和首页识别结果不同。',[1])
        missing=[];mismatch=[];totals=[];absent=[]
        for n,h in enumerate(raw['headers'],1):
            flat=' '.join(h.split())
            if team and not re.search(r'(?<!\d)'+re.escape(team)+r'(?!\d)',flat):missing.append(n)
            seen=PAGEN.search(flat)
            if seen:
                if int(seen[1])!=n:mismatch.append(n)
                if seen[2] and int(seen[2]) not in (len(core),len(pages)):totals.append(n)
            elif not re.search(r'(?m)^\s*'+str(n)+r'(?:\s*/\s*\d+)?\s*$',h):absent.append(n)
        if missing:add('review','页眉队号','顶部区域未读到指定控制号。检查是否漏页、图像化或被裁切。',missing)
        if mismatch:add('review','页码顺序','提取的 Page 数与物理页序不一致。',mismatch)
        if absent:add('review','页码','页面顶部未识别出页码，请按当届规则和模板逐页核对。',absent)
        if totals:add('review','总页数','页眉总页数与 PDF 页数或普通内容页数不一致。',totals)
        if raw['attachments']:add('review','附件','发现 PDF 内嵌文件，核对并移除额外软件、代码包和数据库。')
        if raw['sparse']:add('review','文字层','这些页面正文过少或为图片，字号、匿名和内容检查可能漏检。',raw['sparse'])
        if raw['small']:
            count=sum(i['n'] for i in raw['small'])
            add('review','字号',f'发现 {count} 段文字小于 11.90 PDF 点。要求至少 12 pt；阈值留出 TeX 单位换算差异。上下标、公式和矢量图请逐项复查，位图内文字无法自动核验。',[s['page'] for s in raw['small']])
        if raw['metadata'].get('author'):add('review','文件属性','PDF Author 字段非空，请另存匿名副本并检查批注、标题和附件。')
    if re.search(r'(?i)(?<!\w)(?:ABCDEF|1111111|0000000|XXXXXXX|replace (?:this|with)|enter (?:your|the) summary|use this template|your team number|PLACEHOLDER|TODO|TBD|lorem ipsum)(?!\w)|\[insert\b|待填|待核',text):
        add('review','占位符','发现模板提示、示例队号或未填字段。逐项核实。')
    hints=[x.strip() for x in re.split('[,，、\n;；]',names) if len(x.strip())>1]
    for name in hints:
        hit=[i+1 for i,t in enumerate(pages) if name.casefold() in t.casefold()]
        if hit:add('review','匿名词表','检测到你输入的姓名或机构词。核对上下文，保留必要且合法的来源信息。',hit)
    ident=[i+1 for i,t in enumerate(pages) if re.search(r'\b[\w.-]+@[\w.-]+\.\w+\b|\b(?:our (?:university|college|school|advisor)|advisor(?: name)?\s*:|team members?\s*:|prepared by\s+[A-Z])',t,re.I)]
    if ident:add('review','匿名线索','找到邮件、院校自称或署名线索。请区分引用、题设与个人信息。',ident)
    han=len(re.findall('[\u4e00-\u9fff]',body))
    if han:add('review','英文稿',f'普通内容识别到 {han} 个汉字。核对图中标签、参考文献和粘贴残留。')
    elif len(re.findall('[a-zA-Z]{3,}',body))<20:add('manual','英文稿','可读取英文很少，需人工确认语言与文字层。')
    if content:
        if is_pdf:
            try:features=analyze_pages(core)
            except ValueError:features=draft_features(body);features['pages']=len(core)
        else:features=draft_features(body)
        if found_ai or (ai_marker and not is_pdf):
            if 'ai_report' not in features['sections']:features['sections'].append('ai_report')
            features['section_pages']['ai_report']=found_ai
        elif not ai_marker and 'ai_report' in features['sections']:
            features['sections'].remove('ai_report')
            features['section_pages'].pop('ai_report',None)
        if team:features['team']=team
        sections=features['sections']
        for k in ('summary','assumptions','model','validation','sensitivity','limitations','references'):
            if k not in sections:add('suggest',SECTIONS[k],ACTIONS[k]+' 未识别到对应标题，可在已有段落中表达。')
    if ai_marker and is_pdf and not found_ai:add('review','AI 报告边界','标题或后续内容存在歧义，暂将全部页计入。请核对 AI 报告的位置与当届标题。')
    if used_ai=='yes' or ai_marker:
        if not ai_marker and not found_ai:add('error' if is_pdf and sum(map(len,pages))>=80 else 'review','AI 披露','已注明使用 AI，尚未识别到文末 Report on Use of AI。请按实际使用情况补齐。')
        if used_ai=='no' and ai_marker:add('review','AI 使用','你选择未使用 AI，但文本中出现 AI 报告标题。请核对。')
        ai_ref=r'(?i)\b(?:chatgpt|openai|copilot|claude|gemini|qwen|deepseek|ollama|gpt-[0-9]|codex|LLM|AI[- ]assisted|baidu translate|deepl|generative AI)\b'
        parts=re.split(r'(?im)^\s*(?:[\d.]+\s+)?(?:references?|bibliography|works cited|reference list)\s*$',body,maxsplit=1)
        if not re.search(ai_ref,parts[0]):add('review','AI 文内标注','正文未发现明确工具线索。标明使用位置、具体模型与用途并配引用。')
        if len(parts)<2 or not re.search(ai_ref,parts[-1]):add('review','AI 文献','参考文献中未可靠识别 AI 工具，请核对条目与文内引用。')
        add('manual','AI 记录','核实报告内模型和版本、用途、输入输出记录。按官方翻译或代码辅助等相应示例处理。')
    elif used_ai=='unknown':add('manual','AI 使用','尚未声明是否用过 AI。逐环节核对检索、建模、代码、润色、翻译、作图和自动补全。')
    if re.search(r'(?i)\b(?:figure|table)\s+\?\?|\?\?|\[citation needed\]',body):add('review','交叉引用','出现未解析的编号或引用提示，请重新编译并核查。')
    problem=problem or read_problem
    if content and question:
        from app.roles import classify
        from app.ranking import read_case
        if len(question)==5 and question[-1]!=problem and problem:add('review','历史题号','所选练习题的字母和论文题号不同，请核对。')
        reqs=[r for r in classify(read_case(question),question) if r['kind']=='deliverable']
        if reqs:
            msg='请对照特别交付要求逐条核对受众、篇幅与要点。'
            if 'memo' not in sections:msg+=' 未检测到独立备忘录或信件标题。'
            add('review' if 'memo' not in sections else 'manual','历史原题交付',msg+' '+' '.join(dict.fromkeys(f"{r['id']} {r['text']}" for r in reqs))[:1500])
    add('manual','人工终检','核对所有页面中的人名、学校、批注、图例、年份和页眉。扫描页无法保证完整。')
    issues.sort(key=lambda x:['error','review','suggest','manual'].index(x['level']))
    result=dict(mode='提交版 PDF' if is_pdf else '文本草稿',filename=filename,problem=problem,team=team,year=int(year),
        pages=len(pages) if is_pdf else None,core_pages=len(core) if is_pdf else None,ai_start=found_ai,
        ai_shared_page=shared,issues=issues,counts=dict(Counter(i['level'] for i in issues)),
        small_fonts=raw['small'],rule=RULE,policy=POLICY)
    if not content:return result
    peer=compare(features,problem,ids=ids or None)
    reading=[o for o in json.loads((ROOT/'library/close_reading.json').read_text('utf8')) if o['id'] in peer['sample_ids']] if (ROOT/'library/close_reading.json').exists() else []
    return dict(**result,features=features,editing=edit_notes(body),comparison=peer,reading=reading[:6])
def markdown(r):
    levels={'error':'须核实修正','review':'重点检查','suggest':'写作建议','manual':'人工确认'}
    lines=['# 论文检查与对照','',f"{r['mode']}　{r['filename']}　{r['year']} 年练习　题号 {r['problem'] or '未识别'}",'',
        f"[COMAP 规则]({RULE}) · [AI 政策与示例]({POLICY})。基于 2027 年公布的说明。本文仅为辅助检查，无法代替人工终检或官方裁定。",'']
    if r['pages']:lines += [f"PDF 共 {r['pages']} 页，暂计入上限 {r['core_pages']} 页。AI 报告起始页为 {r['ai_start'] or '未确认'}。",'']
    for code,label in levels.items():
        part=[i for i in r['issues'] if i['level']==code]
        if part:
            lines+=['## '+label,'']
            for i in part:
                pos=('　p. '+', '.join(map(str,i['pages']))) if i['pages'] else ''
                lines+=['- **'+i['rule']+'**'+pos+'　'+i['message']]
            lines+=['']
    if r['small_fonts']:
        lines+=['## 字号复核定位','']
        for s in r['small_fonts']:lines+=[f"- p. {s['page']}　最小 {s['smallest']} pt，示例 {s['size']} pt　{s['example']}"]
    if r['editing']:
        lines+=['','## 英文修改线索','','按上下文判断，不能用词表检测作者身份。','']
        for i in r['editing']:lines+=['- **'+i['phrase']+'**　'+i['advice'],'  > '+i['context']]
    lines+=['','## 结构对照','',compare_markdown(r['comparison'])]
    for s in r['reading']:lines+=['',f"### {s['id']} · {s['title']}",'',s['takeaway'],'',str(s['evidence']),'',s['limit'],'',s['question']]
    return '\n'.join(lines)+'\n'
