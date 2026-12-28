"""Actionable content comparison. Provides draft evidence, a peer anchor, concrete edit and acceptance test."""
from pathlib import Path
from statistics import median
import json,re,hashlib
import numpy as np
from app.reading import ROOT,read_document
from app.ranking import read_case,load
from app.roles import classify
from app.vector import embed,norm
from writing.language import RULES,profile
from writing.check import check,plain_tex,AI_TITLE,clean
from library.compare import SECTIONS,ACTIONS,compare_markdown,compare
from app.assistant import difference

def where(row,pdf):
    if not row:return '全文检索'
    pages=f"第 {row['page']} 页"
    if row.get('end_page'):pages+=f"至第 {row['end_page']} 页"
    return (pages+" · " if pdf else '')+f"第 {row['sentence']} 个英文句段"
def locate(key,pdata,pdf):
    q=pdata['matches'].get(key,[])
    if q:return q[0]
    keys={'baseline':['quantity','validation','aim'],'uncertainty':['quantity','validation'],'validation':['baseline','quantity','aim'],'action':['quantity','limitation'],'sensitivity':['assumption','quantity'],'limitation':['action','quantity'],'quantity':['aim'],'assumption':['aim']}
    for near in keys.get(key,[]):
        if pdata['matches'].get(near):return pdata['matches'][near][0]
    return next(iter(pdata['rows']),None)
def reference(idx,cohort,key):
    pool=[]
    for id in cohort:
        if id in idx and key in idx[id]['markers']:
            mark=idx[id]['markers'][key]
            pool.append(dict(id=id,page=mark['page'],locator=mark['locator'],path=idx[id]['pdf'],title=idx[id]['title']))
    return pool
def repair(s):
    t=s.strip()
    for pat,new in [(r'^(?:It is (?:worth noting|important to note) that|As we all know,?|Needless to say,?|There is no doubt that)\s+',''),
                    (r'\bin order to\b','to'),(r'\bdue to the fact that\b','because'),(r'\butilize\b','use'),(r'\butilized\b','used'),
                    (r'\butilizing\b','using'),(r'\bconducted an analysis of\b','analyzed'),(r'\bmade a comparison (?:of|between)\b','compared'),
                    (r'\ba total of (?=\d)',''),(r'\bin the event that\b','if'),(r'\bis able to\b','can'),(r'\bhas the ability to\b','can'),
                    (r'\bfor the purpose of\b','for'),(r'\bin the present study\b','here')]:
        t=re.sub(pat,new,t,flags=re.I).strip()
    t=t[:1].upper()+t[1:]
    return t if t!=s and not any(difference(s,t).values()) else ''
def analyze_gaps(text,pdata,cohort,idx,pdf,features):
    notes=[];signals=[];n=len(cohort)
    def add(priority,group,title,row,delta,action,example,test,ref=None,kind='带占位符示范',pos=''):
        notes.append(dict(priority=priority,group=group,title=title,where=pos or where(row,pdf),original=row['text'][:450] if row else '',difference=delta,action=action,example=example,test=test,reference=ref,kind=kind))
    def peer(k):
        candidates=reference(idx,cohort,k)
        return candidates[0] if candidates else None
    spans=pdata['rows']
    section_keys={'aim':'introduction','quantity':'summary','assumption':'assumptions','validation':'validation','sensitivity':'sensitivity','limitation':'limitations','action':'conclusion'}
    has_abstract=bool(re.search(r'(?i)\b(summary|abstract)\b',text[:800]))
    if has_abstract:
        # Prefer the actual abstract over the Summary Sheet masthead above it.
        actual=re.search(r'(?im)^[ \t]*(?:summary|abstract)[ \t:]*$',text[:1200].split('\f',1)[0])
        a=text[actual.end():] if actual else re.split(r'(?i)\b(?:summary|abstract)\b(?:\s+sheet)?',text,maxsplit=1)[-1]
        a=re.split(r'(?im)\f|^\s*(?:1[. ]+)?(?:introduction|assumptions?|keywords|key words|background|contents|methods?)\b',a)[0]
        intro=profile([a[:3500]])
        if 'quantity' not in intro['matches']:
            freq=sum('quantity' in idx[x]['summary'] for x in cohort)
            match=next((k for k in reference(idx,cohort,'quantity') if k['page']==1),None)
            add('P1','结构','摘要只交代了过程，需核对数值结论',next(iter(intro['rows']),None),
                f"摘要未匹配到有数值的结果句。{freq}/{n} 份对照稿首页出现这类表达。" if n else '摘要未匹配到数值结果。',RULES['quantity'][2],RULES['quantity'][3],
                '确认数字能回到正文表格，读者只看第一页就能知道结果与基线之差。',match,pos='摘要 · 结果句')
    for k,(label,_,action,ex) in RULES.items():
        ms=pdata['matches'].get(k,[]);refs=reference(idx,cohort,k)
        signals.append(dict(id=k,title=label,count=len(ms),n=n,peer_count=len(refs),example=refs[0] if refs else None,
                            sample=ms[0]['text'][:220] if ms else '',where=where(ms[0],pdf) if ms else '未命中'))
        sec=section_keys.get(k)
        if k=='quantity' and has_abstract and any('摘要只' in it['title'] for it in notes):continue
        if ms:continue
        if k=='figure' and not features.get('figures') and not features.get('tables'):continue
        if k in ['action','aim','figure'] and n and len(refs)/n<.4:continue
        if k=='uncertainty' and not re.search(r'(?i)predict|estim|forecast|regress|simulat|error|model|interval|uncertain',text):continue
        why=(f"在 {n} 篇对照稿中，{len(refs)} 篇出现相关表达，当前草稿未命中。" if n else '草稿未命中相关表达。')
        if sec and sec in features.get('sections',[]):why+=' 已有相应小节标题，请确认里面是否给出了实质证据。'
        row=locate(k,pdata,pdf)
        test={'validation':'至少一个检验没有参与调参，写明失败标准。','uncertainty':'区间两端、抽样单位、覆盖对象及方法可复核。','baseline':'比较两端的样本、指标、单位和时间窗一致。','assumption':'每个关键假设都能指向一个模型项和放宽它的试验。','quantity':'数字、方向、口径和原始表格逐项一致。','action':'明确谁在什么条件下执行哪项行动。','limitation':'指出一个不能外推的情形和对应补救措施。','sensitivity':'至少有一项参数扰动和对应决策变化。'}.get(k,'将补写的结论与题目要求、图表或公式逐项核对。')
        add('P1' if k in ('quantity','baseline','validation') else 'P2','论证' if k not in ('action','aim') else '结构','补查'+label,row,why,action,ex,test,refs[0] if refs else None,pos=(where(row,pdf)+' 附近' if row else '待写段落'))
    for key in ('model','references','notation','summary','assumptions','limitations','sensitivity','validation'):
        if key in features['sections']:continue
        if key in ('assumptions','limitations','sensitivity','validation') and not pdata['matches'].get({'assumptions':'assumption','limitations':'limitation'}.get(key,key)):continue
        avail=[]
        for x in cohort:
            p=idx[x].get('sections',{}).get(key)
            if p:avail.append(dict(id=x,page=p,locator='',section=SECTIONS[key],path=idx[x]['pdf'],title=idx[x]['title']))
        if key not in ('summary','references','model') and len(avail)<max(1,n*.55):continue
        add('P1' if key=='model' else 'P2','结构','定位'+SECTIONS[key],None,
            '没有识别到独立标题。'+(f'{len(avail)}/{n} 份对照稿可直接定位。' if n else '')+' 内容可能已合并在别处。',
            ACTIONS.get(key,'确认现有段落已经回答相应的决策问题。')+' 如果内容齐全，可加交叉引用，无需为凑章节而拆分。','',
            '请队友在一分钟内定位证据，不要求照搬对照稿标题。',avail[0] if avail else None,pos='章节导航')
    seen={}
    for row in spans:
        s=row['text']
        if len(s)>550:continue
        for pat,label,action,k,priority in [
            (r'\b(?:proves? that|caused by|causes?|guarantees?|absolutely|always outperforms?)\b','证据能否支持断言','区分相关、模型假设和因果识别。有设计依据才保留因果表述，否则降低强度并说明其他解释。','limitation','P1'),
            (r'\b(?:highly accurate|very accurate|remarkable|extremely|excellent|very good|significant(?:ly)?|superior|highly effective|highly robust|perfectly)\b','把形容词换成可复核的量','核查本句是否有数值、基线和单位。若写统计显著，说明检验、效应量和区间；不要单凭形容词推断。','quantity','P1'),
            (r'\b(?:this indicates|these results show|it can be seen|as shown in)\b','补足图表到决策的逻辑','指出具体组别、比较方向和幅度，解释这个差距为何足以或不足以改变决策。','figure','P2'),
            (r'\b(?:it is (?:worth noting|important to note) that|as we all know|needless to say|there is no doubt that|in order to|due to the fact that|utiliz(?:e|ed|ing)|conducted an analysis of|made a comparison|has the ability to|is able to)\b','缩短套话，保留变量和数值','用明确主语和动词描述本队做了什么，删除无信息的引导语。','aim','P3')]:
            match=re.search(pat,s,re.I)
            if not match or s in seen.get(label,set()) or len(seen.get(label,set()))>=4:continue
            if k=='limitation' and re.search(r"(?i)\b(?:cannot|can['’]t|does not|did not|do not|could not|no evidence (?:shows|suggests|that)|insufficient (?:evidence|to)|not enough to|fails? to)\b[^.;!?]{0,82}$",s[:match.start()]):continue
            seen.setdefault(label,set()).add(s)
            patched=repair(s) if priority=='P3' else ''
            ex=patched or RULES[k][3]
            if k=='limitation':
                ex='We observed [association] in [sample]. This comparison alone cannot establish causality.'
                m=re.search(r'(?i)\bproves? that (.{1,80}?) causes? (.{1,80}?)[.!?]?\s*$',s)
                if m and not re.search(r'\d|\[|\\|[%$]',s):
                    ex=f'The analysis examines the association between {m[1]} and {m[2]}. It does not establish a causal effect.'
                    patched=ex
            ref=peer(k)
            note='原句出现“'+match[0]+'”。'+(f'{len(reference(idx,cohort,k))}/{n} 篇对照稿出现“'+RULES[k][0]+'”相关表达。可回到所列页码核对其证据。' if ref else '该提示来自本句语义线索。')
            add(priority,'英文',label,row,note,action,ex,'核对原句数字、单位、术语、引用和限定词。' if patched else '用实测值替换方括号后再核对原表。',ref,'原句改写候选' if patched else '带占位符示范')
    if pdf and features.get('section_pages',{}).get('validation') and features['section_pages'].get('model'):
        if features['section_pages']['validation']<features['section_pages']['model']:
            add('P2','结构','核对模型与验证的阅读顺序',None,'验证标题出现在模型标题之前。','若先展示结果，补一行模型定义和方法节指引。','', '从验证统计量可直接追溯其模型和训练数据。',peer('validation'))
    return notes,signals
def coverage(key,pdata):
    if not key:return []
    rows=classify(read_case(key),key)
    reqs=[r for r in rows if r['kind'] in ('task','deliverable') and len(r['text'])>20]
    body=[r for r in pdata['rows'] if len(r['text'])>=28][:640]
    if not reqs:return []
    if not body:return [dict(id=r['id'],page=r['page'],task=r['text'],match=None,flag=True) for r in reqs]
    req=embed([r['text'] for r in reqs])
    cand=embed([r['text'][:520] for r in body])
    sim=req@cand.T
    # High E5 cosine alone is not proof. Use cross-document candidate margin plus content overlap.
    result=[]
    for row,v in zip(reqs,sim):
        j=int(v.argmax());score=float(v[j]);matched=body[j];margin=score-float(np.median(v))
        def substance(s):
            drop=set('based this these their from could might would should model models data using which with that other results some your more what each have information will analysis consider example different'.split())
            return {w.rstrip('s') for w in re.findall('[a-z]{4,}',s.lower()) if w not in drop}
        words=substance(row['text'])
        overlap=words & substance(matched['text'])
        flag=bool(score<.79 or margin<.025 or (len(words)>=3 and not overlap))
        result.append(dict(id=row['id'],page=row['page'],task=row['text'],match=matched,flag=flag,similarity=round(score,3),shared=sorted(overlap)))
    return result
def review(path=None,text='',filename='',problem='',ids=None,question='',**kw):
    if path:
        text=read_document(path,ocr=False)[0]
        filename=filename or Path(path).name
    if not text.strip():raise ValueError('请选择草稿或粘贴英文段落。')
    if not problem and question:problem=question[-1]
    r=check(path,text=text,filename=filename,problem=problem,ids=ids)
    if ids:
        r['comparison']=compare(r['features'],'',ids=ids)
        r['reading']=[x for x in load('library/close_reading.json',[]) if x['id'] in r['comparison']['sample_ids']][:6]
    pdf=bool(path and str(path).lower().endswith('.pdf'))
    if filename.lower().endswith('.tex'):text=plain_tex(text)
    text=re.sub(r'(?m)^#{1,6}\s+','',text)
    pages=text.split('\f')
    if r['ai_start']:
        pages=pages[:r['core_pages']]
        if r.get('ai_shared_page') and pages:
            pages[-1]=clean(pages[-1])
            boundary=AI_TITLE.search(pages[-1])
            if boundary:pages[-1]=pages[-1][:boundary.start()]
    stats=profile(pages)
    idx=load('library/english_index.json',{})
    cat=load('library/catalog.json',[])
    for p in cat:
        if p['id'] in idx:idx[p['id']]['sections']=p['features']['section_pages']
    # Exclude the same PDF even if it was renamed before upload.
    digest=hashlib.sha256(Path(path).read_bytes()).hexdigest() if pdf else None
    cohort=[k for k in r['comparison']['sample_ids'] if k in idx and idx[k]['sha256']!=digest]
    if cohort!=r['comparison']['sample_ids']:
        r['comparison']=compare(r['features'],'' if ids else r['problem'],ids=cohort)
        r['reading']=[s for s in r['reading'] if s['id'] in cohort]
    n=len(cohort)
    if question:
        cohort.sort(key=lambda key:(key[:4]+key[5:6])!=question)
    checks,signals=analyze_gaps('\f'.join(pages),stats,cohort,idx,pdf,r['features'])
    coverage_rows=coverage(question,stats)
    weak=[q for q in coverage_rows if q.get('flag')]
    if weak:
        checks.insert(0,dict(priority='P1',group='任务覆盖',title='逐问查漏',where='题面 '+', '.join(i['id'] for i in weak[:10]),original='',
            difference=f"有 {len(weak)} 个任务句段没有匹配到明显相关的英文论证。可能使用了不同措辞，定位结果不证明漏答。",
            action='从“原题证据”里打开弱匹配问题，逐项补充变量、输出量、检验和小问结论。用原题编号关联图表。',example='',test='每一问都能定位到具体结果、图表或有理由的范围说明。',reference=None,kind=''))
    checks.sort(key=lambda i:(i['priority'],i['group']!='英文'))
    medians=[idx[k]['median_length'] for k in cohort if idx[k]['median_length']]
    # Only comparison material is exposed. Layout findings appear exclusively in the other view.
    return dict(problem=r['problem'],question=question,comparison=r['comparison'],features=r['features'],reading=r['reading'],
                notes=checks,signals=signals,coverage=coverage_rows,summary=dict(n=n,units=stats['sentences'],median_words=stats['median_length'],
                reference_median=median(medians) if medians else None,urgent=sum(x['priority']=='P1' for x in checks),weak=len(weak)),
                limitation="英文表达按语义功能的关键词和句段检测。PDF 页码指实际页序，句段为自动切分。样本可读稿与正式提交版可能不同，频率不代表写作标准。示范中未提供的证据用方括号标出。")
def report(data):
    lines=['# 论文差异与修订清单','',data['limitation'],'',f"匹配 {data['summary']['n']} 份可分析的英文稿，优先核对 {data['summary']['urgent']} 项。",'']
    for i,x in enumerate(data['notes'],1):
        lines+=[f"## {x['priority']} · {i}. {x['title']}",'',x['where'],'']
        if x['original']:lines+=['> '+x['original'],'']
        lines+=[x['difference'],'',x['action'],'']
        if x['example']:lines+=[x['kind'],'','> '+x['example'],'']
        ref=x.get('reference')
        if ref:lines+=[f"参考 {ref['id']} 的 PDF 第 {ref['page']} 页，"+('检索 '+ref['locator'] if ref['locator'] else '核对'+ref.get('section','章节'))+'。','']
        lines+=['- [ ] '+x['test'],'']
    lines+=['## 英文表达功能对比','','| 功能 | 草稿命中句数 | 参考稿命中篇数 |','|---|---:|---:|']
    for s in data['signals']:lines+=[f"| {s['title']} | {s['count']} | {s['peer_count']} / {s['n']} |"]
    if data['coverage']:
        lines+=['','## 逐问覆盖','','匹配只是定位线索，需核对内容是否真的回答该问题。','']
        for q in data['coverage']:
            lines+=[f"### {q['id']} · "+('优先核对' if q['flag'] else '找到候选段落'),'',q['task'],'']
            if q['match']:lines+=['> '+q['match']['text'][:460],'']
    lines+=['',compare_markdown(data['comparison'])]
    return '\n'.join(lines)+'\n'
