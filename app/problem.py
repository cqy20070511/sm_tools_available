"""Offline study report. Program output is kept distinct from quotations and human labels."""
from __future__ import annotations
from pathlib import Path
import re,hashlib,json
from collections import Counter
from functools import lru_cache
import numpy as np
from app.ranking import ROOT,load,read_case,recommender,CUES,method_hits,cue_hits
from app.roles import classify
from app.reading import data_scope,normalize
from app.vector import embed

WORK={
'optimize':('列决策变量、单位、预算、硬约束和目标方向。先造一个可行解，再求更优解。','逐条回代约束，列出最大违约量、最优界或相对简单方案的改善。','pareto'),
'simulate':('画输入、状态与输出，列收支关系、初值、边界条件和时间步。','在零输入、极限情形与步长减半时复算，比较误差及守恒残差。','line'),
'estimate':('把观测方程和未知量分列，先检查数据能识别单个参数还是只能识别参数组合。','用留出观测复算。画残差，构造第二组同样吻合观测的参数，说明不确定性。','residual'),
'predict':('固定预测起点、提前期和预测单位。先算朴素基线，再滚动验证，保留每折误差。','报告样本外误差和预测区间覆盖率。不得用未来变量或同一事件的后续信息。','band'),
'compare':('写清谁做决定和评价指标方向。先看原始量与等权结果，再改变权重与标准化方式。','给出排序翻转点，列出不同利益相关方偏好的差异。','interval'),
'network':('定义节点、边、方向、容量与权重，核查孤点、自环和重复边。','对受影响最大的连边做移除与恢复实验，报告可达性或流量变化。','route'),
'policy':('列基线政策、干预对象、资源、时间窗和受益群体。先说明数据是否支持因果解释。','逐项追溯证据，比较无干预及反例情景，写出成本、触发条件和退出条件。','paired'),
'classify':('定义正类和错判损失。保留独立验证组，特征预处理仅在训练折拟合。','同一阈值比较召回、误报与校准曲线，并给出错判个案。','calibration'),
'spatial':('统一坐标系、空间单元与时间口径，区别没有观测与观测为零。','分片留出，改变网格大小检查边界效应和空间泄漏。','heatmap')}
ROLE_NAMES={'task':'分析任务','optional':'可选与示例','deliverable':'特别交付','context':'背景与未分类','title':'题名','format':'通用格式','constraint':'限制'}
FOCUS={
'2026A':[10,12,46,9,18,24],'2026B':[47,13,25,14,18],'2026C':[25,24,22,19,21,18],
'2026D':[14,13,20,22,19,18],'2026E':[11,29,31,12,18,35],'2026F':[33,34,27,20,28,23],
'2025A':[9,24,18,19,26],'2025B':[14,18,38,31,20],'2025C':[19,20,22,24,44,45,23],
'2025D':[17,16,26,36,38,13],'2025E':[9,12,40,18,35],'2025F':[39,27,23,19,28],
'2024A':[9,12,18,24],'2024B':[12,26,13,18,24],'2024C':[42,43,22,19,24,21],
'2024D':[30,14,12,18,31],'2024E':[31,19,38,24,18],'2024F':[28,23,16,18,27]}
def canonical(t):
    t=re.sub(r'(?m)^\s*\|.*?(?:comap|mathmodels).*?\|.*$','',t,flags=re.I)
    return re.sub(r'[\W_]+','',normalize(t).lower())
@lru_cache(maxsize=1)
def known():
    lookup={}
    for i in load('corpus/problems.json'):
        if i['chars']:lookup[hashlib.sha256(canonical(read_case(i['id'])).encode()).hexdigest()]=i['id']
    return lookup
def question_choice(text):
    m=re.search(r'(?im)^\s*(?:20\d\d\s+)?(?:[IM]CM\s+(?:Weekend\s+\d\s+)?)?problem\s+([A-FYZ])\s*[:.\n\-]|(?:^|\s)([A-FYZ])\s*题',text[:800])
    return ((m[1] or m[2]).upper() if m else '')
def loc(r):return f"p.{r['page']} · {r['id']}"
def resource_matches(text,recs,problem,key,scope):
    keywords=' '+re.split(r'(?i)your (?:pdf )?solution of no more|Report on Use of AI|COMAP.{1,15}AI policy',text)[0].lower()+' '+' '.join([item['id'] for item in recs['methods'][:5]])+' '+(key or '').lower()+' '
    matches=[]
    for link in load('docs/resources.json',[]):
        tags=[t for t in link['tags'] if (re.search(r'\b'+re.escape(t.lower())+r'\b',keywords) if t.isascii() else t in keywords)]
        score=2.4*bool(key and key in link['tags'])+len(tags)+.4*bool(problem and problem in link['types'])
        pos=int(link['id'][1:])
        if key in FOCUS:
            if pos not in FOCUS[key]:continue
            score=50-FOCUS[key].index(pos)
        elif (link['group']=='数据' and (not tags or problem and problem not in link['types'])) or (link['group']=='复现' and len(tags)<2 and key not in link['tags']):continue
        if link['group']=='复现' and not tags and key not in FOCUS:continue
        if link['group'] in ['官方','写作','工具'] or not score:continue
        if link['group']=='数据' and scope['status']=='restricted':continue
        matches.append({**link,'hit':tags,'score':round(score,2)})
    return sorted(matches,key=lambda v:-v['score'])
def related_papers(recs,problem,key):
    rows=load('library/catalog.json',[])
    near=[i['id'] for i in recs['neighbors']]
    local=[];official=[]
    for r in rows:
        code=str(r['year'])+r['problem']
        same=code==key
        if same and r.get('verified'):official.append(r)
        if not r.get('features') or not r.get('verified'):continue
        weight=100*same+(25-near.index(code) if code in near else 0)+7*bool(problem and problem==r['problem'])+.01*(r['year']-2000)
        why='同年同题' if same else '相似任务' if code in near else '相同题号' if problem and problem==r['problem'] else '跨题型写作参考'
        local.append((weight,{**r,'why':why}))
    local=sorted(local,key=lambda x:-x[0])
    return [x[1] for x in local[:6]],official
def task_intent(s,ordered):
    # Do not infer an objective function from prose such as "at a minimum".
    s=re.sub(r'\bat (?:a |the )?(?:minimum|maximum)\b|\bas a minimum\b|\bcountries\b',' ',s,flags=re.I)
    if re.search(r'\b(?:advise|recommend|suggest|should (?:choose|adopt|invest)|inform [\w ]{0,22}committees?)\b|给出建议|是否建议',s,re.I):
        return 'policy'
    if re.search(r'\b(?:predict\w*|forecast\w*|most likely to|will (?:do|earn|improve)|projection[s]?)\b|预测|未来.{0,8}趋势',s,re.I):
        return 'predict'
    if re.search(r'\b(?:relationship between|effect of|impact of|factors (?:seem|are)|certainty of)\b|影响因素|相关关系',s,re.I):
        return 'estimate'
    if re.search(r'\b(?:compare|contrast|more important|most important|more effective|more accurate|more efficient)\b|比较|评估',s,re.I):
        return 'compare'
    # Use whole matches even for regular expressions with capture groups.
    signals={k:{x[0].lower() for x in re.finditer(p,s,re.I)} for k,(_,p) in CUES.items()}
    return max(ordered,key=lambda k:len(signals[k]))

def detail_cards(rows,recs,methods):
    task=[r for r in rows if r['kind']=='task' and r.get('signal')!='constraint']
    if not task:return []
    ev=embed([r['text'] for r in task])
    sim=ev@recommender().method_vectors.T
    prior={m['id']:max(0,(8-i)/8) for i,m in enumerate(recs['methods'])}
    ids=[m['id'] for m in methods]
    result=[]
    for i,r in enumerate(task):
        kw=method_hits(r['text'],methods)
        v=sim[i]
        z=(v-v.mean())/max(.00001,v.std())
        q=z*.29+np.array([.8*prior[k]+.62*min(2,len(kw[k])) for k in ids])
        selected=task_intent(r['text'],[t['id'] for t in recs['tags']])
        if re.fullmatch(r'(?i)(?:why|how so|why not|为什么|为何)[?？. ]*',r['text']) and result:
            selected=result[-1]['intent']
        sel=[methods[j]['id'] for j in np.argsort(-q)[:2]]
        action=WORK[selected]
        result.append(dict(row=r['id'],intent=selected,methods=sel,work=action[0],test=action[1],chart=action[2]))
    return result
def analyze(text='',key='',problem=''):
    if key:text=read_case(key)
    if not text or len(text.strip())<12:raise ValueError('请提供完整的题面、至少一个问题及其输入条件。')
    if len(text)>250000:raise ValueError('文本过长。请只上传题面，不要附上原始大数据表。')
    if not key:key=known().get(hashlib.sha256(canonical(text).encode()).hexdigest(),'')
    if problem and problem not in list('ABCDEFYZ'):raise ValueError('题型应为 A–F、Y 或 Z。')
    declared=key[-1] if key else question_choice(text)
    problem=problem or declared
    rows=classify(text,key)
    for row in rows:
        if row['kind']=='task' and (row['signal']=='constraint' or
            re.search(r'(?i)\b(?:must|should|required to)\s+(?:completely |fully )?(?:document|cite|list|credit)\s+(?:the |all |your |data |any )*sources?\b|(?:必须|务必|须|需)(?:完整)?(?:说明|注明|列出|标明)(?:所有|各项)?(?:资料|数据)?来源',row['text'])):
            row.update(signal='constraint',kind='constraint',hard=True)
    scope=data_scope(rows)
    recs=recommender().analyze(text,key or None)
    methods=recommender().methods
    cards=detail_cards(rows,recs,methods)
    resources=resource_matches(text,recs,problem,key,scope)
    pubs,winning=related_papers(recs,problem,key)
    counts=Counter(i['kind'] for i in rows)
    charts=load('figures/cases.json',{}).get(key,[])
    if not charts:
        charts=[dict(chart=WORK[t['id']][2],purpose=t['title'],mapping=WORK[t['id']][0],risk=WORK[t['id']][1]) for t in recs['tags'][:3]]
    caution=[]
    if key and key[:4]<'2016':caution.append('2016 年前的字母体系与现在不同，按具体任务选法。')
    if problem and declared and problem!=declared:caution.append(f'你所选的 {problem} 题与文件识别的 {declared} 不同，请核对。')
    if recs['low_evidence'] and not key:caution.append('题面与历史题库的匹配较弱。先看问题原文与数据要求，再决定用哪些方法。')
    if len(text)<180:caution.append('文本较短，可能缺少限制和交付要求。')
    if not counts['task']:caution.append('未能可靠识别核心任务，请展开全部段落核查或补充题面。')
    if key and recs['case'].get('ocr'):caution.append('这道历史题经过 OCR，请核对数字、专名和图表。')
    # Some user files contain additional data, an appendix, or a partial extraction.
    if not key and re.search(r'(?i)attached|provided data|附[件表]|\.csv\b|\.xlsx\b',text):caution.append('提到数据或附件，需另行核对文件是否完整，程序无法由题面推断附件中未给出的数值。')
    if scope['status']=='restricted':caution.append('已隐藏外部数据门户。背景材料和往届代码仅供理解方法，请逐一核对许可范围。')
    info=dict(key=key,problem=problem,title=recs['case']['name'] if key else '自定义题面',rows=rows,counts=dict(counts),scope=scope,
              ranking=recs,cards=cards,resources=resources,charts=charts,papers=pubs,winners=winning,caution=caution,
              input_sha256=hashlib.sha256(text.encode('utf8')).hexdigest())
    return info

def markdown(info):
    m={i['id']:i for i in recommender().methods}
    rank=info['ranking'];case=rank['case'];rows=info['rows'];byid={r['id']:r for r in rows}
    a=[f"# {info['key']} {info['title']} · 读题与实验计划",'']
    if case:a+=[f"[{case['source']} · {case['title']}]({case['url']})　[COMAP 入口]({case['official']})",'',case['hint'],'']
    a+=[f"识别到 {len(info['cards'])} 个任务句段、{info['counts'].get('deliverable',0)} 个特别交付句段和 {info['counts'].get('optional',0)} 个可选句段。句段可能重复，同一小问的多条要求需要合并。",'',
        ('本题有逐句校订标签。' if rows[0]['curated'] else '句段由本地模型和规则分类。')+' R 编号可在末尾核对。方法和工作安排均为备赛建议，题面原文优先。','',
        '## 先确认边界','',info['scope']['note'],'']
    a.extend('- '+s for s in info['caution'])
    if case:
        for f in case['attachments']:a.append(f"- 题给附件 `corpus/raw/{f}`")
    ids=set()
    for r in info['scope']['evidence']+[r for r in rows if r['kind'] in ('constraint','deliverable') or (r['hard'] and r['kind'] not in ('title','format','context'))]:
        if r['id'] not in ids:a.append(f"- {loc(r)}　{r['text']}");ids.add(r['id'])
    a+=['','## 按任务安排实验','']
    for n,card in enumerate(info['cards'],1):
        r=byid[card['row']]
        a+=[f"### {n}. {CUES[card['intent']][0]} · {loc(r)}",'','> '+r['text'],'',
            '备选方法包括'+'、'.join(m[s]['title'] for s in card['methods'])+'。'+card['work'], '', '验证时，'+card['test'],'']
    a+=['## 优先试哪种方法','']
    for item in rank['methods'][:6]:
        s=m[item['id']]
        why='本题研读建议' if item['historical'] else ('匹配了 '+', '.join(item['why']) if item['why'] else '历史相似性与算法语义推荐')
        a += [f"### {s['title']} · {why}",'',s['plain'],'',f"- 输入　{s['inputs']}",f"- 基线　{s['baseline']}",f"- 检验　{s['validation']}",f"- 注意　{s['pitfalls']}",
             f"- 练习　`.venv\\Scripts\\python.exe methods\\run.py {item['id']}`",'']
    a+=['## 可选与示例','']+[f"- {loc(r)}　{r['text']}" for r in rows if r['kind']=='optional']
    a+=['','## 建议图表','']
    for ch in info['charts']:a.append(f"- **{ch['chart']}**　{ch['purpose']}　{ch['mapping']}　{ch['risk']}")
    a+=['','## 对照阅读','']+[f"- [{i['id']} · {i['name']}]({i['url']})　{i['hint']}" for i in rank['neighbors'][:5]]
    for p in info['papers']:a.append(f"- [{p['id']} · {p['title']}]({p.get('author_url') or p['source_url']})　{p['award']}，{p['why']}。本地缓存 `{p['local_path']}`")
    a+=['','## 资料与实现','']
    for s in info['resources'][:15]:a.append(f"- [{s['title']}]({s['url']})　{s['note']}")
    a+=['','## 角色分工与交付','',
        '- 建模同学先为每问确定输出、可检验的假设和一个最简基线。把模型参数、单位和边界写给编程同学。',
        '- 编程同学冻结数据版本与切分规则，输出行级结果、误差、参数扰动表和作图数据。记录随机种子及复现命令。',
        '- 写作同学用原题编号逐问核销，先留出专属交付物篇幅，再写结果与摘要。最终检查格式、匿名、来源与 AI 披露。','',
        '## 题面证据索引','', '下面是自动分段后的文本。附录、参考文献、图表与公式可能未完整提取，仍须对照源文件。','']
    for r in rows:a.append(f"- {loc(r)}　{ROLE_NAMES.get(r['kind'],'其他')}　{r['text']}")
    return '\n'.join(a)+'\n'
