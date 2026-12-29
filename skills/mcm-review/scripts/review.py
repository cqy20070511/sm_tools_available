"""Portable candidate comparison and revision tracking. See SKILL.md for manual checks."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from scan_paper import locate, SIGNS, outline, write, read_units, display

RULES = {
 'superiority':('P1','比较优势','compare metric',r'\b(?:outperform\w*|superior|best|better|more accurate|most accurate|improv\w* by)\b|最优|优于|更准确',
      '在同一批评价对象上标明基准、指标、方向、差值和单位，再决定保留或收窄比较范围。'),
 'test':('P1','外推能力','test metric',r'\b(?:generaliz\w*|generalisi\w*|predictive accuracy|real.world performance|future accuracy)\b|泛化|外推',
      '核查划分是否早于特征筛选，给出独立测试误差和训练截止时点。'),
 'robust':('P1','稳健性','change',r'\b(?:robust\w*|stable|insensitive)\b|稳健|鲁棒|不敏感',
      '给出基准、扰动区间、变化对象和推荐反转点。未反转只适用于实际覆盖的区间。'),
 'causal':('P1','因果措辞','',r'\b(?:caus(?:es?|ed|al)|leads? to|due to|attribut\w+ to)\b|导致|因果|归因于',
      '区分情景模拟、相关和识别出的干预效应。核查对照构造、共同趋势或替代解释，必要时改为有条件的关联表述。'),
 'significance':('P1','显著性','',r'\bsignificant(?:ly)?\b|显著',
      '区分实际幅度和统计显著性。前者报差值与单位，后者须交代检验、统计量、样本单位及区间。'),
 'empty':('P2','英文结论范围','',r'\b(?:obviously|clearly|perfect(?:ly)?|very (?:good|effective|accurate)|it is (?:easy|clear) to see|comprehensive and effective|proves? that)\b',
      '把主观程度词换成可复核的主语、比较动作、结果以及条件。保留无法排除的替代解释。')
}
CLAIMS={k:re.compile(r[3],re.I) for k,r in RULES.items()}
VALUE=re.compile(r'(?i)\b(RMSE|MAE|MAPE|accuracy|AUC|recall|precision|F1|Brier score|CRPS|SMAPE)\b\s*(?:of|is|was|=|:|reached|equals)?\s*([0-9]+(?:\.[0-9]+)?)(\s*[%％])?')
TOKEN=re.compile(r'[a-z][a-z0-9-]{2,}|[一-鿿]{2,}|\b\d{4}\b')
STOP=set('the and or an our for will using given from this that model have were are should which results what with use determine'.split())


def terms(text):
    words=set(TOKEN.findall(text.lower()))-STOP
    return {s for w in words for s in ([w[i:i+2] for i in range(len(w)-1)] if re.match('[一-鿿]',w) else [w])}


def align(req,entries):
    tokens=[terms(e['text']) for e in entries]
    counts=Counter(k for row in tokens for k in row)
    rows=[]
    for loc,text in req:
        target=terms(text)
        scores=[]
        for i,row in enumerate(tokens):
            common=row&target
            if not common:continue
            scores.append((sum(1/counts[k]for k in sorted(common)),i,sorted(common)))
        scores.sort(key=lambda t:(-t[0],t[1]))
        rows.append({'requirement':loc,'anchors':[{'at':entries[i]['loc'],'overlap':shared} for _,i,shared in scores[:3]]})
    return rows


BREAK=re.compile(r'[.!?;。！？；]|\b(?:but|however|yet|whereas|instead)\b|但(?:是)?|然而|不过',re.I)
DENY=re.compile(r"""(?ix)
    \b(?:no\s+(?:direct\s+|clear\s+|conclusive\s+)?(?:evidence|support|proof|indication)|
    (?:not|cannot|never|n['’]t|fail(?:s|ed)?\s+to|unable\s+to)\s+
    (?:independently\s+|necessarily\s+|reliably\s+)?(?:prove|indicate|claim|mean|suggest|assume|demonstrate|establish|support|imply|guarantee|confirm|show|conclude|infer|assert|attribute))\b
    [^,，]{0,65}$|\b(?:not|never|cannot|no|without)\s+(?:necessarily\s+|statistically\s+|always\s+|very\s+|directly\s+|be\s+){0,3}$
    |(?:不能|无法|难以|不足以|并未|没有)(?:据此|直接|充分)?(?:证明|断言|说明|表明|得出|推断|支持|确定|显示|认为)[^，,]{0,24}$
    |(?:不具备|无法|不能|不可|未能|未必|并非|不|没有|并未|未)(?:直接|显著|充分|更好地|统计上|统计学)?$
    """)


def affirmative(text,match):
    prefix=re.sub(r"n['’]t\b", " not",BREAK.split(text[:match.start()])[-1],flags=re.I)
    if DENY.search(prefix):return False
    # Postposed qualifications, e.g. "a causal effect cannot be inferred".
    suffix=BREAK.split(text[match.end():])[0]
    return not re.match(r'(?i)^(?:\s+(?:effects?|claims?|relationship|association|links?|interpretation))?\s+(?:cannot be|is not|are not|was not)\s+(?:established|proved|inferred|warranted|supported|demonstrated)|^(?:关系|能力|性)?(?:无法|不能|尚未|并不|不足|不成立)',suffix)


def detect(entries):
    found=[]; metrics={}
    for i,row in enumerate(entries):
        for key,rx in CLAIMS.items():
            m=next((x for x in rx.finditer(row['text']) if affirmative(row['text'],x)),None)
            if not m:continue
            priority,label,needed,_,action=RULES[key]
            neighborhood = [x for x in entries[max(0,i-2):i+3] if x['section']==row['section']]
            have={s for x in neighborhood for s in x['signs']}
            missing=[SIGNS[k][0] for k in needed.split() if k not in have]
            found.append({'key':key,'at':row['loc'],'priority':priority,'label':label,
                          'trigger':m.group(0),'check':action,'nearby_missing':missing})
        for m in VALUE.finditer(row['text']):
            metric=m.group(1).upper()
            slot='summary' if row['section']=='summary' else 'body'
            metrics.setdefault(metric,{'summary':[],'body':[]})[slot].append((row['loc'],m.group(2)+('%'if m.group(3) else '')))
    for k,r in metrics.items():
        if not r['body']:continue
        for loc,value in r['summary']:
            if value not in {v for _,v in r['body']}:
                found.append({'key':'number','at':loc,'priority':'P0?','label':'同名指标数值待核',
                              'trigger':k+' '+value,'nearby_missing':[],
                              'check':'正文候选 '+', '.join(l+' '+v for l,v in r['body'][:4])+
                                      '。先核对对象、版本、单位、分母、百分比和舍入，再判断是否真的冲突。'})
    return sorted(found,key=lambda x:x['priority'])


def validate_derived(p):
    if not isinstance(p,dict) or not all(isinstance(p.get(k),str) for k in ('source','fingerprint')):
        raise ValueError('结构记录缺少来源标识')
    if not isinstance(p.get('signals'),dict):raise ValueError('结构记录缺少信号表')
    for k,v in p['signals'].items():
        if k not in SIGNS or not isinstance(v,list) or not v or not all(isinstance(x,str) and re.fullmatch(r'p\.\d+/L\d+|L\d+|¶\d+',x) for x in v):
            raise ValueError('结构记录含不可解读的定位')
    return p


def compare(args):
    draft,entries=locate(args.draft)
    revised,after=locate(args.revised) if args.revised else (None,None)
    samples=[];warnings=[]
    known={x['fingerprint'] for x in (draft,revised)if x}
    if args.topic and args.topic not in 'ABCDEF':raise ValueError('题号须为 A–F')
    for f in args.peer:
        try:
            p,_=locate(f)
            samples.append(p)
        except Exception as ex:
            warnings.append(f"{f.name} 无法读取 · {ex}")
    for f in args.anatomy:
        bundle=json.loads(f.read_text('utf-8-sig'))
        if bundle.get('schema')!='mcm-anatomy-1':
            raise ValueError('仅支持由 scan_paper.py 生成的 anatomy.json')
        samples.extend(validate_derived(p) for p in bundle['papers'])
        warnings.extend(bundle.get('warnings',[]))
    peers=[]
    seen_teams={x.get('team')for x in [draft,revised]if x and x.get('team')}
    for p in samples:
        if p['fingerprint'] in known or p.get('team') in seen_teams:
            warnings.append(p['source']+' 与现有稿件文件或队号重复，已跳过。');continue
        known.add(p['fingerprint'])
        if p.get('team'):seen_teams.add(p['team'])
        peers.append({'id':p['source'],'spots':{k:v[0] for k,v in p['signals'].items()},'unit':p['unit'],'sparse':p['sparse']})
    mode='用户样本'
    if not args.peer and not args.anatomy:
        mode='内置历史英文作者稿索引，仅作参照'
        data=json.loads((Path(__file__).resolve().parents[1]/'references/benchmarks.json').read_text('utf-8'))
        peers=[x for x in data if (not args.topic or x['id'].split('-')[1]==args.topic)
               and x['id'].split('-')[-1] not in seen_teams and x['id'] not in {a.stem for a in (args.draft,args.revised)if a}]
    if not peers:warnings.append('没有可用的独立样本，以下仅检查本稿，不能报告同类差异。')
    diffs=[]
    for k,(name,_) in SIGNS.items():
        at=[(p['id'],p['spots'][k])for p in peers if k in p['spots']]
        diffs.append({'key':k,'name':name,'draft':draft['signals'].get(k,[])[:5],
                      'peers':at,'after':revised['signals'].get(k,[])[:5] if revised else None})
    req=[]
    if args.requirements:
        for u,ln,line in read_units(args.requirements):
            if line.strip():req.append((f'p.{u}/L{ln}'if args.requirements.suffix.lower()=='.pdf'else '¶'+str(u)if args.requirements.suffix.lower()=='.docx'else 'L'+str(u),line))
        if not req:warnings.append('题面没有可用文字。先做 OCR 或提供逐问清单。')
    else:warnings.append('没有题面，无法判定逐问覆盖。')
    report={'schema':'mcm-review-1','draft':draft,'revision':revised,'group':mode,'samples':peers,
            'warnings':warnings,'comparisons':diffs,'flags':detect(entries),'requirements':align(req,entries)}
    if revised:
        report['new_flags']=detect(after)
        report['new_requirements']=align(req,after)
    return report


def render(report):
    peers=report['samples'];n=len(peers)
    out=['# 文稿对照底稿',f"{report['group']}，独立来源候选 {n} 份。PDF 用物理页与页内提取行，DOCX 用段序，其他用源行。关键词、数值差异及近邻匹配均待核。"]
    out.extend('- '+str(w) for w in report['warnings'])
    if peers:
        out+=['## 同组表达差异','按文档计有无，未检出不等于缺失。OCR、英汉差异和段落合并会影响命中。']
        for r in sorted(report['comparisons'],key=lambda d:(bool(d['draft']),-len(d['peers']))):
            marks=r['peers']
            if not marks and not r['draft'] and not r['after']:continue
            sample='、'.join(k+' '+p for k,p in marks[:2])
            compare='先回查本稿是否已用其他写法表达' if not r['draft'] and marks else '核对两边证据的适用条件'
            out.append(f"- {r['name']} · 本稿 {', '.join(r['draft']) or '—'} · 参照 {len(marks)}/{n} {sample} · {compare}"+
                       (' · 修订稿 '+(', '.join(r['after']) or '—') if r['after'] is not None else ''))
    for key,heading in [('flags','本稿'),('new_flags','修订稿')]:
        if key not in report:continue
        out+=['## '+heading+'的主张核验']
        if not report[key]:out.append('无命中，仍需逐条读图表和结论。')
        for i,f in enumerate(report[key],1):
            miss='附近两行内未检出'+'、'.join(f['nearby_missing'])+'。' if f['nearby_missing'] else ''
            out.append(f"- {i} · {f['priority']} {f['at']} · {f['label']}（{f['trigger']}）{miss}{f['check']}")
        rows=report['requirements'if key=='flags'else 'new_requirements']
        if rows:
            out+=['## '+heading+'的题面定位','按共享词及词频召回候选，需人工按交付对象、时点、单位和证据核验。']
            for row in rows:
                out.append('- '+row['requirement']+' → '+('，'.join(a['at']+'（'+'/'.join(a['overlap'][:4])+'）' for a in row['anchors']) or '无共享词，人工回查'))
    if report['revision']:
        out+=['## 修订前后需重新检查的主张','命中减少可能只是删掉了关键词，请回到原判断和补充的证据。']
        before=Counter(f['label'] for f in report['flags'])
        after=Counter(f['label'] for f in report['new_flags'])
        for k in sorted(before.keys()|after.keys()):out.append(f'- {k} · {before[k]} → {after[k]}')
    out+=[outline(report['draft'])]
    if report['revision']:out+=[outline(report['revision'])]
    out+=['## 参照来源']
    for p in peers:
        out.append('- '+p['id']+' '+(p.get('source') or p.get('unit',''))+
                   (' · 稀少页 '+str(p.get('sparse')) if p.get('sparse')else ''))
    return '\n\n'.join(out)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description='生成论文比对候选，保留来源、分母和复查边界。')
    ap.add_argument('draft',type=Path)
    ap.add_argument('--peer',action='append',type=Path,default=[])
    ap.add_argument('--anatomy',action='append',type=Path,default=[])
    ap.add_argument('--topic',type=str.upper,choices=list('ABCDEF'),help='仅筛选内置样本')
    ap.add_argument('--requirements',type=Path)
    ap.add_argument('--revised',type=Path)
    ap.add_argument('--out',required=True,type=Path)
    args=ap.parse_args()
    try:
        report=compare(args)
        write(args.out,'review',report,render(report))
        print(f"{len(report['samples'])} 份参照候选，{len(report['flags'])} 条待核主张。{args.out}")
    except Exception as ex:ap.error(str(ex))
