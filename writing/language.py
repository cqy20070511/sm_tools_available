"""Recognize rhetorical functions rather than rank authors or count generic AI words."""
from pathlib import Path
from collections import Counter
import re,json,hashlib,statistics,unicodedata
import pymupdf as fitz
from app.reading import ROOT
from library.features import heading,SECTION_RE
RULES={
'aim':('问题与对象',r'\b(?:our (?:goal|objective|task)|we (?:aim(?:ed)?|seek|sought|investigate[d]?|examine[d]?|study|studied|address(?:ed)?|estimate[d]?|predict(?:ed)?|analy[sz]ed?|evaluate[d]?|assess(?:ed)?|compare[d]?)|our study|this (?:study|paper) (?:aims|investigates|addresses|develops|examines)|to (?:address|determine|estimate|assess|solve|explore|quantify))\b','摘要开头写清要为谁决定什么、用什么量来比较方案。','We estimate [outcome and unit] for [population or scenario] to help [recipient] decide [action].'),
'quantity':('有量纲或比较对象的结果',r'(?:\b(?:increas|decreas|reduc|improv|reach|estimat|predic|achiev|chang|declin|ris|fell|dropp|gain|yield|cost|save|obtain|differ|lower|higher|mean|median|accuracy|error|RMSE|MAE|Brier|AUC)\w*\b.{0,85}[-+−]?\d+|\b\d+(?:\.\d+)?\s*%|\b\d+(?:\.\d+)?\s*(?:hours?|minutes?|USD|kWh|tonnes?|days?|km|points?|(?:truck)?loads?|litres?|liters?|kg)\b)','把“效果好”改成同一测试集上的对照数值，补样本、指标方向、单位和范围。','Across [held-out units], [metric] changed from [baseline] to [estimate] [unit].'),
'baseline':('基线和对照',r'\b(?:baseline|benchmarks?|na[iï]ve|compar(?:ed|ison) (?:with|to|against|between)|relative to|versus|outperform\w*|in contrast (?:with|to)|control group)\b','明确比较对象、相同的数据窗口和计算预算。用同一单位写出差值。','We compared [method] with [baseline] on the same [test cases] using [metric].'),
'assumption':('假设与依据',r'\b(?:we assume|assum(?:e|ed|ing) that|this assumption|assumption \d|is justified|for simplicity)\b','为影响结论最大的假设写出依据，并说明放宽它后重算哪个结果。','We assume [condition] because [evidence]. We relax it in [test] and report the change in [outcome].'),
'validation':('模型验证',r'\b(?:out[- ]of[- ]sample|held[- ]out|hold[- ]out|test (?:set|dataset|data|sample)|cross[- ]validat\w*|backtest\w*|validat(?:e|ed|ing|ion)|prediction errors?|observed (?:values?|data)|goodness of fit)\b','另留未用于拟合的观测或设计守恒、极限和小规模精确解检验。说明失败判据。','We fitted [parameters] on [training units] and evaluated [metric] on [independent units].'),
'uncertainty':('误差范围与不确定性',r'\b(?:confidence intervals?|prediction intervals?|credible intervals?|percentiles?|bootstrapp?\w*|standard errors?|uncertaint\w*|interquartile|error bounds?|[0-9]+% (?:CI|PI))\b','区分参数区间和未来结果区间，写明重采样单位或上下界来源。','Resampling [independent unit] gave an interval of [lower, upper] for [quantity].'),
'sensitivity':('敏感性与决策翻转',r'\b(?:sensitivity|sensitive to|varying|perturb\w*|robustness|varied (?:from|by|between)|stress test)\b','先给参数变化范围的依据，再指出哪个值会改变选择，或在哪个测试范围内保持不变。','As [input] varied from [lower] to [upper], [decision] changed at [threshold].'),
'limitation':('适用范围与局限',r'\b(?:limitation\w*|may (?:not|underestimate|overestimate)|cannot (?:account|determine|rule|distinguish|capture)|is limited to|does not (?:account|capture|include)|restricted to|remains uncertain|should be interpreted|is unlikely to)\b','指出结论在哪种新场景可能失效，偏差会如何影响建议，再写下一步可取得的证据。','Because [missing factor] was unavailable, the estimate may [direction of bias] when [condition].'),
'action':('行动建议与受众',r'\b(?:recommend\w*|should (?:choose|adopt|prioritize|invest|focus|use|consider|increase|decrease)|we (?:suggest|advise|propose)|our advice)\b','将建议落实到责任人、触发值和复查周期，保证建议可由正文结果推出。','We recommend [action] for [decision maker] while [condition] holds. Reassess the decision when [trigger].'),
'figure':('图表引证',r'\b(?:as (?:shown|illustrated|seen|depicted) in|(?:figure|fig\.|table)\s*\d+[a-z.]?\s+(?:shows|illustrates|indicates|summarizes|compares|suggests|reveals|presents)|(?:from|in|see) (?:figure|fig\.|table)\s*\d+)','正文指出图中哪一处支持判断，注明组别、单位和反例，不重复图题。','Figure [number] shows that [difference] was largest for [group], where [metric] reached [value and unit].')}
PATS={k:re.compile(v[1],re.I) for k,v in RULES.items()}
_BACKMATTER=re.compile(
    r'^[ \t#*]*(?:\d+(?:\.\d+)*[.)]?[ \t]+)?(?:'
    r'references?(?:\s+list)?|bibliography|works\s+cited|'
    r'report\s+(?:on|of)\s+(?:the\s+)?use\s+of\s+(?:ai|artificial\s+intelligence)(?:\s+tools?)?|'
    r'(?:AI|Artificial\s+Intelligence)\s+(?:Use|Using|Usage)\s+Report|'
    r'use\s+of\s+AI(?:\s+tools?)?\s+report|appendix(?:[ \t]+[A-Z])?|appendices'
    r')[ \t:.*]*$', re.I|re.M)
_RUNNING=re.compile(r'^[^\n]{0,42}(?:Team[ \t]*#?[ \t]*\d{5,}|Page[ \t]+\d+[ \t]+of[ \t]+\d+)[^\n]{0,56}$',re.I|re.M)
_FOLIO=re.compile(r'^(?:(?:[A-Z]{1,12}\s*[/|·–-]\s*)|(?:page|p\.)\s*)?(\d{1,3})(?:\s*(?:/|of)\s*\d{1,3})?$',re.I)

def _without_footers(pages):
    """Strip recurring footers anchored by a matching last-line page number."""
    rows=[p.rstrip().splitlines() for p in pages]
    numbered={}
    repeats=Counter()
    for i,lines in enumerate(rows,1):
        mark=_FOLIO.fullmatch(lines[-1].strip()) if lines else None
        if not mark or int(mark[1])!=i:continue
        j=len(lines)-2
        while j>=0 and not lines[j].strip():j-=1
        label=' '.join(lines[j].split()) if j>=0 else ''
        numbered[i]=(j,label)
        if label and len(label)<=100 and not re.search(r'\d|[.!?]$',label):
            repeats[label]+=1
    for i,lines in enumerate(rows,1):
        if i in numbered and (len(numbered)>=2 or re.search('[a-zA-Z]',lines[-1])):
            j,label=numbered[i]
            lines=lines[:j] if repeats[label]>=2 else lines[:-1]
        yield '\n'.join(lines)

def _body_pages(pages):
    """Preserve page numbers and body text preceding an appendix or references."""
    prepared=[]
    for i,page in enumerate(_without_footers(pages),1):
        page=unicodedata.normalize('NFKC',page).replace('\r\n','\n').replace('\r','\n')
        if (re.search(r'(?im)^\s*(?:table of )?contents\s*$',page[:450]) or page.count('...')>10) and len(pages)>1:continue
        page=_RUNNING.sub('',page)
        stop=_BACKMATTER.search(page)
        if stop:page=page[:stop.start()]
        page=page.strip()
        if prepared and prepared[-1]['page']==i-1 and prepared[-1]['text']:
            prev=prepared[-1]
            unfinished=not re.search(r'[.!?]["”)\]]?\s*$',prev['text'])
            if unfinished and re.match(r'[a-z]',page):
                # Require a sentence ending, not the decimal point in a measurement.
                tail=re.match(r'(?s).{1,600}?[.!?]["”)]?(?=\s|$)',page)
                if tail and not re.search(r'\n\s*\n',tail[0]):
                    continued=re.search(r'[a-z]-$',prev['text'])
                    prev['text']=(prev['text'][:-1] if continued else prev['text']+' ')+tail[0]
                    prev['tail']=' '.join(tail[0].split())
                    page=page[tail.end():].strip()
        prepared.append(dict(page=i,text=page,tail=''))
        if stop:break
    return prepared

def sentences(page):
    t=unicodedata.normalize('NFKC',page)
    t=re.sub(r'(?im)^[^\n]{0,60}?(?:Team[ \t]*#[ \t]*\d+|Team Control Number|Page[ \t]+\d+[ \t]+of[ \t]+\d+)[^\n]{0,65}$',' ',t)
    t=re.sub(r'(?<=[a-z])-\s*\n\s*(?=[a-z])','',t)
    t=re.sub(r'(?m)^\s*(?:#{1,6}\s*)?(?:[0-9. ]{0,10})?(?:Summary(?: Sheet)?|Abstract|[A-Z][a-z]+(?: [a-zA-Z-]+){0,6})\s*$',lambda m:'' if heading(m[0].strip()) and any(p.search(heading(m[0].strip())) for p in SECTION_RE.values()) else m[0],t)
    t=re.sub(r'(?m)^.*?(?:\. ?){6,}.*$',' ',t)
    for line in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9“(\[])|\n\s*\n',t):
        value=' '.join(line.split())
        if len(re.findall(r'[A-Za-z]{2,}',value))>=4 and len(value)<1600:yield value
def profile(pages):
    found={};summary=set();length=[];rows=[]
    for unit in _body_pages(pages):
        i,page=unit['page'],unit['text']
        is_home=(i==1 and re.search(r'(?i)summary|abstract',page[:650]))
        for n,s in enumerate(sentences(page),1):
            words=len(re.findall(r"[a-zA-Z]+(?:[-'][a-zA-Z]+)*",s))
            if 5<=words<=110:length.append(words)
            row=dict(page=i,sentence=n,text=s)
            if unit['tail'] and s.endswith(unit['tail']):row['end_page']=i+1
            rows.append(row)
            for k,pat in PATS.items():
                if pat.search(s):
                    found.setdefault(k,[]).append(row)
                    if is_home:summary.add(k)
    return dict(matches=found,summary=sorted(summary),sentences=len(rows),rows=rows,median_length=statistics.median(length) if length else None)

def _locator(key,rows,texts):
    """Check search terms against a physical page, including for cross-page matches."""
    ranked=sorted(rows,key=lambda row: ('end_page' in row,not 50<len(row['text'])<300))
    for row in ranked:
        for hit in PATS[key].finditer(row['text']):
            terms=' '.join(hit[0].split()[:4])[:42].strip()
            for page in range(row['page'],row.get('end_page',row['page'])+1):
                if terms and terms.casefold() in texts[page-1]:
                    return dict(page=page,sentence=row['sentence'],count=len(rows),locator=terms)
    return None

def build_index():
    idx={}
    for item in json.loads((ROOT/'library/catalog.json').read_text('utf8')):
        if not item.get('features') or not item.get('local_path'):continue
        f=ROOT/item['local_path']
        with fitz.open(f) as d:
            pages=[page.get_text() for page in d]
        p=profile(pages)
        texts=[' '.join(unicodedata.normalize('NFKC',s).split()).casefold() for s in pages]
        examples={}
        for k,ms in p['matches'].items():
            # Store only a short keyword locator; no corpus of other teams' prose.
            mark=_locator(k,ms,texts)
            if mark:examples[k]=mark
        idx[item['id']]=dict(title=item['title'],pdf=item['local_path'],summary=p['summary'],markers=examples,sentences=p['sentences'],
                              median_length=p['median_length'],sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    (ROOT/'library/english_index.json').write_text(json.dumps(idx,indent=2,ensure_ascii=False),encoding='utf8')
    print(len(idx),'profiles')
if __name__=='__main__':build_index()
