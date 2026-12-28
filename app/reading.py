"""Extract problem elements with document coordinates. Preserve unselected sentences for audit."""
from __future__ import annotations
import re,unicodedata,os,io,zipfile
from pathlib import Path
from collections import OrderedDict

ROOT=Path(__file__).resolve().parents[1]
def read_document(path,ocr=True):
    path=Path(path)
    if path.stat().st_size>65*1024**2:raise ValueError('文件超过 65 MiB，请单独提供题面或论文。')
    suffix=path.suffix.lower()
    warnings=[]
    if suffix=='.pdf':
        import pymupdf as fitz
        pages=[]
        with fitz.open(path) as d:
            if d.needs_pass:raise ValueError('PDF 已加密，请提供可读取的文件。')
            if len(d)>160:raise ValueError('文件页数超过 160，请只选需要的部分。')
            for p in d:
                text=p.get_text()
                if ocr and len(text.strip())<70 and p.number<12 and (p.get_images() or len(p.get_drawings())>100):
                    try:
                        dpi=max(36,min(200,int(72*2600/max(p.rect.width,p.rect.height))))
                        tp=p.get_textpage_ocr(language='eng+chi_sim',tessdata=os.path.relpath(ROOT/'app/tessdata'),dpi=dpi,full=True)
                        text=p.get_text(textpage=tp)
                        warnings.append(f'第 {p.number+1} 页使用本地 OCR。请核对公式、上下标与数字。')
                    except Exception as e:
                        warnings.append(f'第 {p.number+1} 页无法完成 OCR，请粘贴该页文字。')
                if not text.strip():warnings.append(f'第 {p.number+1} 页没有读出文字。')
                pages.append(text)
        value='\f'.join(pages)
    elif suffix=='.docx':
        import docx
        check_zip(path)
        doc=docx.Document(path)
        chunks=[]
        for part in doc.iter_inner_content():
            if hasattr(part,'rows'):
                for row in part.rows:chunks.append('\t'.join(c.text for c in row.cells))
            else:chunks.append(part.text)
        value='\n'.join(chunks)
        warnings.append('Word 的页码、脚注、文本框和复杂公式可能无法还原。请用最终 PDF 复核。')
    elif suffix in ('.txt','.md','.tex'):
        data=path.read_bytes()
        try:value=data.decode('utf-8-sig')
        except UnicodeDecodeError:
            try:value=data.decode('gb18030')
            except UnicodeDecodeError:raise ValueError('无法识别文本编码，请另存为 UTF-8。')
    else:raise ValueError('支持 PDF、DOCX、TXT、MD 和 TEX 文档。')
    if not value.strip():raise ValueError('没有读到文字。请核对文件或直接粘贴文本。')
    return value,warnings

def check_zip(path):
    with zipfile.ZipFile(path) as z:
        if len(z.infolist())>5000 or sum(i.file_size for i in z.infolist())>250*1024**2:raise ValueError('文件解压后过大，无法在轻量预览中处理。')

# A code-point normalization step is needed for Symbol and Wingdings bullets.
BULLET=r'(?:[•●○◦▪■◆▸➢\uf0b7\uf0a7\uf0d8\uf06f]|[oO](?=\s+[A-Z])|[-–](?=\s)|(?:\(?\d{1,2}[.、)]|\([a-h]\)|[a-h][.)])(?=\s|[\u4e00-\u9fff]))'
HEADER=re.compile(r'^(?:(?:\d{4}\s+)?[IM]CM(?:\s+Weekend\s+\d)?\s*$|(?:20\d\d\s+)?[IM]CM\s+(?:Weekend\s+\d\s+)?Problem\s+[A-FYZ]\b|(?:\d{4}\s+)?Problem\s+[A-FYZ]\s*:|Page\s+\d+\s+of\s+\d+\s*$|Tools for Teaching \d{4}|Other Problems of the First Ten Years)',re.I)
STOP=re.compile(r'^(?:Comments by the Contest Director|Citation and Referencing Directions|(?:COMAP(?:’s|.s)?\s+)?(?:Policy on (?:the )?Use|Use of (?:Large Language Models|AI Tools) in COMAP)|Report on Use of AI(?: Tools)?\s*$|NEW MCM/ICM:|References?\s*:?\s*$|Glossary\s*:?\s*$|Data (?:Dictionary|Description)\s*:?\s*$|Appendix(?:\s+[A-Z])?(?:\s*:.*)?\s*$|参考文献\s*$|附录\s*[一二三A-C]?\s*$)',re.I)
FORMAL=re.compile(r'(?:\bsummary sheet\b|table of contents|your (?:pdf )?solution (?:of|should|must)|follow (?:the )?COMAP|(?:submission|solution|report) (?:is|must be|should be) limited|AI (?:use|tools?|report|policy)|\bchatgpt\b|report on use of|generative AI tool|\bpage limit\b|you may use up to|additional AI|minimum page length|your completed solution|COMAP.*submission|Report on the use|submission process|team control number|提交格式|摘要页|页数上限)',re.I)
DELIVER=re.compile(r'\b(?:memorandum|memos?|letters?|non-technical (?:paper|report|summary)|article|handout|flyer|advertising sheet|executive summary|policy brief|press release|brochure|poster|news(?:paper)? (?:story|report)|fact sheet|one(?:-| )page (?:summary|report)|briefing|slide deck)\b|备忘录|建议信|非技术|致.+信|新闻稿|宣传页|海报|简报',re.I)
MUST=re.compile(r'\b(?:must|only|solely|not (?:allowed|permitted|satisfy)|restricted to|without (?:an|the)|prohibit(?:ed)?|at (?:least|most)|no more than|cannot|do not|shall|need to|are required to|open licen[sc]e|limited to|include .{0,50}intervals?)\b|必须|仅(?:可|能|限)|只(?:可|能|用)|至少|不得|不能|禁止|不超过|限制为',re.I)
VERB=r'(?:develop|build|design|construct|find|determine|estimate|model|compare|explain|evaluate|analyse|analyze|propose|use|create|identify|forecast|predict|discuss|include|describe|provide|apply|test|assess|extend|consider|recommend|explore|write|prepare|address|give|calculate|investigate|justify|derive|choose|select|quantify|suggest|summarize|examine|simulate|optimize|adapt|validate|illustrate|list|produce|present|demonstrate|rank|formulate|implement|perform|outline|show|support|make|repeat|devise|detail|measure|state|answer|solve|decide|modify|map|generate|incorporate|review|communicate)'
ASK=re.compile(r'(?:^|\b(?:you|your team|team|then|also|please|should|must|shall|asked to|need to|want you to|like you to|task is to|required to|is to|your group to|to|and|finally)\s+|[,:]\s+)'+VERB+r'\b|\b(?:your (?:model|analysis|team|task|group|approach)|you are (?:asked|to)|you have been (?:asked|hired)|what (?:is|are|if)|how (?:many|much|would|do|can|should|well))\b|[?？]|请|要求|建立|建模|估算|提出|比较|预测|给出|设计|分析|研究|量化|形成|评估|确定|制定|解释|计算|证明|识别|绘制|检验|找出|探究|选择|评价|优化|求解|提供|说明|撰写|回答',re.I)
SOFT=re.compile(r'\b(?:you (?:may|might|could)|you are free|as (?:an )?example|for (?:instance|example)|suggestions? only|not required|optional|if desired|some examples|might consider)\b|可选|例如|不必|并非必须|可以考虑|仅供参考',re.I)
NO_EXTERNAL=re.compile(r'(?:\bonly\b.{0,65}\b(?:provided|supplied|given|included|following|this|these|two|three|data sets?|data files?)\b|\b(?:only|exclusively)\s+(?:use|rely on|utilize)\b.{0,80}\bdata\b|\busing (?:only|just) the (?:data|two|provided)|\b(?:not|no|cannot)\s+(?:use |include )?(?:any )?(?:external|outside|additional|other)\s+data|\bus(?:e|ing)\b.{0,60}\bprovided\b.{0,30}\bonly\b|(?:仅限|只能|只可|仅可|仅用|只用).{0,15}(?:题给|给定|提供|附件|数据)|(?:不得|禁止|不能).{0,12}(?:外部|其他|额外).{0,8}数据)',re.I)
DATA=re.compile(r'\b(?:data(?:set| sets?| files?)?|provided files?|sources?)\b|数据|资料|附件|表格',re.I)
OPTIONAL_SET=re.compile(r'(?:just some thoughts|as inspiration|not attempt to address all|some examples you might|以下仅供参考|以下为可选)',re.I)
SEPARATOR=re.compile(r'(?<=[?!。？！])\s*|(?<=[.])\s+(?=[A-Z"“\[(])|(?<=[；;])\s*(?=[\u4e00-\u9fff])')
def normalize(text):
    t=unicodedata.normalize('NFKC',text).replace('\r\n','\n').replace('\r','\n').replace('\x00','').replace('\xad','')
    t=t.replace('‐','-').replace('‑','-').replace('\u200b','')
    t=re.sub(r'(?<=\w)-[ \t]*\n[ \t]*(?=[a-z])','-',t)
    return t

def _paragraphs(text):
    for page,part in enumerate(normalize(text).split('\f'),1):
        buf=[];start=1;bullet=False
        def block():
            s=' '.join(buf)
            s=re.sub(r'(?<=[\u4e00-\u9fff]) +(?=[\u4e00-\u9fff])','',s)
            return page,start,bullet,s
        for line_no,line in enumerate(part.split('\n'),1):
            l=' '.join(line.split())
            if re.search(r'(?:©\s*\d{4} by COMAP|info@comap\.(?:com|org)|^\|\s*www\.comap\.)',l,re.I):continue
            if re.match(r'^(?:\d{1,3}|[a-zA-Z])$',l):continue
            if STOP.search(l) and (page>1 or line_no>8 or 'Director' in l):
                if buf:yield block()
                return
            marked=re.match(r'^'+BULLET+r'\s*',l)
            head=bool(re.match(r'^(?:requirements?|your task|the task|problem [A-FYZ]|part [IVX0-9]+|task\s+[0-9]|问题[一二三四五六0-9]|任务[一二三四五六0-9])\b',l,re.I))
            if not l or marked or head or HEADER.match(l) or (buf and re.search(r'[.!?。？！:：]$',buf[-1])) or sum(map(len,buf))>1500:
                if buf:yield block()
                buf=[];bullet=False
            if not l:continue
            if not buf:start=line_no;bullet=bool(marked or head)
            if marked:l=l[marked.end():]
            buf.append(l)
        if buf:yield block()

def split_text(t):
    # Protect abbreviations. Keep "U.S." in a single clause.
    x=re.sub(r'(?i)\b(?:i\.e\.|e\.g\.|U\.S\.|U\.K\.|Dr\.|Mr\.|Fig\.|No\.|et al\.)',lambda m:m[0].replace('.','\u2024'),t)
    for item in SEPARATOR.split(x):
        if item.strip():yield item.replace('\u2024','.').strip()

def analyze_lines(text):
    rows=[]
    lines=[part.split('\n') for part in normalize(text).split('\f')]
    opt_set=False;sample_set=False;postscript=False
    for p,line,bullet,paragraph in _paragraphs(text):
        if re.match(r'^(?:your (?:pdf )?solution (?:of|should)|one[- ]page summary sheet)',paragraph,re.I):postscript=True
        if re.match(r'(?i)^some examples you might',paragraph):sample_set=True
        elif sample_set and not re.match(r'(?i)^(?:season\s+\d+|e\.g\.|for (?:example|instance))',paragraph):sample_set=False
        if OPTIONAL_SET.search(paragraph) and not sample_set:opt_set=True
        if re.match(r'(?i)^(?:your (?:PDF )?solution|requirements?|finally,|part [IVX]|task \d|提交要求)',paragraph):opt_set=False
        for j,s in enumerate(split_text(paragraph)):
            if len(s)<4:continue
            heading=bool(HEADER.search(s) and len(s)<130 and not ASK.search(s[16:]))
            doc=bool(DELIVER.search(s) and not re.search(r'(?i)summary sheet',s))
            if doc and re.search(r'(?i)\b(?:letters?|articles?)\b',s):
                doc=bool(re.search(r'(?i)(?:letter to|article for|write|submit|compose|prepare|produce|provide|pages?|editor|paper|deliverable|newspaper|recommendations? (?:in|as))',s))
            formal=bool(FORMAL.search(s)) or bool(re.fullmatch(r'(?:One[- ]page )?(?:Summary|[Rr]eferences?(?: [Ll]ist)?|[Aa]ppendices|[Rr]eport on Use of AI(?: Tools)?)\.?',s))
            rule=bool(MUST.search(s) or NO_EXTERNAL.search(s) and DATA.search(s))
            opt=bool((opt_set or sample_set or SOFT.search(s) and not rule) and not doc)
            hit=bool(ASK.search(s) or (j==0 and bullet and len(s)>30 and not re.match(r'^(?:season\s+\d+|table\s+\d+|[^\s]+\.(?:csv|xlsx|zip))',s,re.I)))
            if heading:kind='title'
            elif doc:kind='deliverable'
            elif formal:kind='format'
            elif postscript and not rule:kind='context'
            elif opt:kind='optional'
            elif hit:kind='task'
            elif rule:kind='constraint'
            else:kind='context'
            if re.match(r'^(?:model|use|include|estimate)\s+(?:is|are|was|of|[0-9])\b',s,re.I) and not rule:kind='context'
            marker=re.match(BULLET,lines[p-1][line-1].strip()) if bullet and j==0 else None
            rows.append(dict(id=f'R{len(rows)+1}',page=p,line=line,text=s,kind=kind,hard=rule and not formal,bullet=bullet and j==0,marker=marker[0] if marker else ''))
    return rows

def data_scope(rows):
    restricted=[r for r in rows if DATA.search(r['text']) and NO_EXTERNAL.search(r['text']) and not re.search(r'not only|not (?:limited|restricted) to|not required|can also use|not the only|not solely|only traded|并非仅|不限于',r['text'],re.I)]
    extra=[r for r in rows if DATA.search(r['text']) and re.search(r'(?:may|can|permitted|free to|allowed).{0,45}(?:supplement|other|add|include|collect|use)|additional (?:data|resources)|may be used|允许|可以.{0,8}(?:收集|补充|外部)',r['text'],re.I)]
    licensed=[r for r in rows if re.search(r'open licen[cs]e|freely (?:accessible|available)|开放许可|可自由使用',r['text'],re.I)]
    status='restricted' if restricted else 'open_license' if licensed else 'supplement' if extra else 'unspecified'
    note={'restricted':'题面含限用指定数据的表述。模型与检验先只用题给数据，外部背景和例外逐句复核。','open_license':'题面对许可或可获取性有要求。逐个记录来源、许可、单位和验证用途。','supplement':'题面提及补充资料。先检查允许的范围，逐一标注来源和用途。','unspecified':'没有识别到明确的数据边界。人工复核题面及附件说明后再引入外部数据。'}[status]
    return dict(status=status,note=note,evidence=list(OrderedDict((r['id'],r) for r in restricted+licensed+extra).values())[:8])
def training_text(text):
    out=[]
    for r in analyze_lines(text):
        if r['kind'] in ('title','format','deliverable'):continue
        t=re.sub(r'https?://\S+|(?:19|20)\d\d\s*(?:[IM]CM)?\b|\b(?:problem [a-fyz]|[IM]CM|COMAP)\b|[\w.-]+\.(?:csv|xlsx|zip|pdf)\b',' ',r['text'],flags=re.I)
        if len(t.split())<3 and not re.search('[\u4e00-\u9fff]',t):continue
        out.append((r['kind'] in ('task','constraint'),t))
    return ' '.join(t for _,t in sorted(out,key=lambda v:not v[0]))[:10400] or ' '.join(text.split())[:5000]
