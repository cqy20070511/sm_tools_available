"""Portable shortlisting and slot checks. No network, model or project install required."""
import argparse
from collections import Counter
import json
from math import log
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1] / 'references'
SLOT = re.compile(r'\[([^\[\]\n]+)\]')
# Shortlisted frames distinguish nearby meanings, but never serve as a translation.
FOCUS = {
 'first_stable':'f7d78d3af81e8b', 'order_stable':'f16bcb96f6fbc4',
 'value_close':'f26d97d2dc881b', 'order_changed':'f9881af8ebfc99',
 'first_changed':'f18ef8bfff224e', 'down_by':'fa3b2becdbf9b2',
 'down_to':'fec35f1fa117a1', 'up_by':'f6fab5d6acd02c', 'up_to':'fcf477d7850a62',
 'not_significant':'f6951f343e6bae','no_causal_claim':'ffea4a4431459a',
}
ALIASES = [
 ('空的|漏记|空格|空值|缺了|没填|缺失','缺失值 填补'),
 ('调参|改权重|来回调|上下调|动一动|换参数','敏感性 参数 改变'),
 ('排名|排位|名次|先后|顺序|排序|排出来', '排序 名次'),
 ('头名|第一|冠军|最好的|优胜|首选', '排名第一 方案'),
 ('往后推|预测|以后|将来|未来','预测 预报'),
 ('指标|误差|差值|偏差','误差 衡量'),
 ('不确定|范围|区间','区间 不确定性'),
 ('验证|检验|测试|留出|没见过','验证 测试集'),
 ('一问|上一步|上个模型|前面算|前一步','第一问 前一阶段 输入 输出'),
 ('图上|这张图|图里|图中','图 展示'),
 ('分两批|分开|切分|拆开|划分','划分 训练集 测试集'),
 ('做不到|不足|缺陷|局限','限制 局限'),
 ('挂钩|关系|相关|有关|联系','相关性 关联'),
 ('基线|老办法|基准|原来那个','基准 比较'),
 ('下跌|减少|下降|降低|掉到|少了','降低 下降'),
 ('上升|增长|增加|升高|多了','提高 增长'),
]


def terms():
    pairs=[]
    for line in (ROOT/'terms.txt').read_text('utf8').splitlines():
        if '|' in line:
            keys,value=line.split('|',1)
            pairs.extend((k,value) for k in keys.split())
    return sorted(pairs,key=lambda p:-len(p[0]))


def frames():
    return [json.loads(s) for s in (ROOT/'frames.jsonl').read_text('utf8').splitlines() if s]


def signals(q):
    active=set()
    notes=[]
    has=lambda p:bool(re.search(p,q,re.I))
    if has('第一|冠军|首选|头名|最好|优胜|顺序|名次|排序|排位|排名|先后|排出来|位次'):
        first=has('第一|冠军|头名|首选|排在最前|最好|优胜|榜首')
        stable=has('没.{0,3}[改变动换]|不变|还是|照旧|一样|相同|同一个|一直是|依旧|保持|始终|总是|都是它|稳住')
        changed=has('换了|翻转|反转|变了|有变|不同|不一样|改了名次|发生了变化')
        if has('不一样|并非|不总是|不一定'): stable=False
        if has('几乎|大致|差不多|基本|大体|很少'):
            notes.append('近似不变不等于完全不变，请核查逐次排序及并列名次。')
        elif stable or changed:
            active.add(('first' if first else 'order')+('_stable' if stable else '_changed'))
        notes.append('首选未变、完整排序未变、各项分数接近需要三种不同证据。')
    elif has('变化很小|影响很小|差不多|没怎么变|相差不大|几乎没|不太受影响|没啥影响|基本没动'):
        active.add('value_close')
        notes.append('数值接近需注明范围或容差，不能推出排名不变。')
    for direction,verbs in [('down','降低|减少|下降|降|跌|掉|少'), ('up','提高|增加|上升|涨|升|多')]:
        if has('(?:'+verbs+')(?:了)?(?:到|至)'): active.add(direction+'_to')
        elif has('(?:'+verbs+')了'): active.add(direction+'_by')
    if any(x.endswith(('_by','_to')) for x in active) or has('%|百分|百分点'):
        notes.append('分清终值 to、差值 by、相对变化 % 与绝对百分点。')
    if has('不显著|未达.{0,4}显著|没有.{0,10}显著差异'):
        active.add('not_significant')
        notes.append('未检出统计显著差异不能写成等效。需确认检验、显著性水平与方向。')
    if has('因果|导致|引起|造成|影响了|带来'):
        notes.append('观察关联与因果效应需要不同证据。')
        if has('不代表|不能|无法|不等于|不意味着|并非|不一定|不足以|说不准'):active.add('no_causal_claim')
    if has('不一定|不总是|并非|没有降|没有升|没降|没升|尚未|不比|未必|未能|不曾|没法|没少|没多'):
        active.difference_update(k for k in list(active) if k.endswith(('_by','_to','_changed','_stable')))
        notes.append('保留否定的作用范围。肯定式候选只可借句法。')
    return active,notes


def tokens(text):
    pieces=re.findall(r'[\u3400-\u9fff]+|[a-z]+[a-z0-9-]*|\d+(?:\.\d+)?',text.lower())
    out=set()
    for s in pieces:
        if not '\u3400'<=s[0]<='\u9fff':
            out.add(s)
            continue
        for n in (1,2,3):
            out.update(s[i:i+n] for i in range(len(s)-n+1))
    return out


def rank(q,bank,active,limit):
    docs=[]
    df=Counter()
    for p in bank:
        core=' '.join([p['zh'],p.get('title',''),p['en']])
        feats=tokens(core)
        more=tokens(' '.join(p.get('queries',[]))+' '+str(p.get('tags','')))
        docs.append((p,core,feats,more))
        df.update(feats|more)
    # Avoid retrieving on generic question filler alone (e.g. "我想…").
    original=tokens(q)-{'我想','想说','我要','我的','我们','关于','这个','怎么','英文','英语','表达','翻译','如何','用词','一句','想要'}
    extra=tokens(' '.join(v for r,v in ALIASES if re.search(r,q))) - original
    def weight(t):
        return (.1 if len(t)==1 else 1.0)*log((len(docs)+1)/(df[t]+.5))
    favored={FOCUS[k] for k in active}
    penalized=set(FOCUS.values())-favored if favored else set()
    ranked=[]
    for p,core,feats,more in docs:
        common=(feats|more)&original
        concept=(feats|more)&extra
        focus=p['id'] in favored
        if not focus and not any(len(t)>1 for t in common|concept):
            continue
        if p['id'] in penalized:continue
        score=sum(weight(t)*(1 if t in feats else .88) for t in sorted(common))
        score+=.35*sum(weight(t) for t in sorted(concept))
        score/=max(len(feats|more),10)**.3
        if q.lower() in core.lower():score+=2
        if focus:score+=100
        ranked.append((score,p))
    return [p for score,p in sorted(ranked,key=lambda item:-item[0])[:limit]]


def render(row,fields):
    options=[dict(label='基础写法',en=row['en'])]+row.get('variants',[])
    slots=sorted(set(t for x in options for t in SLOT.findall(x['en'])))
    build=lambda s:SLOT.sub(lambda m:fields.get(m.group(1),m.group()),s)
    return dict(id=row['id'], group=row['group'],zh=row['zh'],note=row.get('note',''),
                slots=slots,unfilled=sorted(set(slots)-fields.keys()),
                variants=[dict(label=x['label'],en=build(x['en'])) for x in options])


def usage(q,limit):
    usage_data=json.loads((ROOT/'usage.json').read_text('utf8'))
    query=tokens(q)
    results=[]
    for phrase,n,total,source,idx in usage_data['items']:
        note=usage_data['gloss'][idx]
        text=phrase+' '+note
        overlap=query.intersection(tokens(text))
        exact=q.lower() in text.lower()
        if exact or any(len(t)>1 for t in overlap):
            value=(100*exact + sum(len(t)**2 for t in overlap) + log(1+total)/4)
            results.append((value,dict(phrase=phrase,note=note,occurrences=n,papers=total,example=source)))
    return [item for _,item in sorted(results,key=lambda row:-row[0])[:limit]]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query',nargs='?',default='')
    parser.add_argument('--mode',choices=['frame','method','usage','term'],default='frame')
    parser.add_argument('--group',help='Restrict frames to one section')
    parser.add_argument('--id',help='Exact frame or method id')
    parser.add_argument('--set',action='append',default=[],metavar='SLOT=EN')
    parser.add_argument('--limit',type=int,default=4)
    opts=parser.parse_args()
    q=opts.query.strip()
    if not q and not opts.id:parser.error('Provide an intent, search term or --id.')
    if not 1<=opts.limit<=30:parser.error('--limit must be 1 to 30')
    if opts.set and not opts.id:parser.error('Check the intended frame first; --set requires --id')
    if opts.id and opts.mode in ('usage','term'):parser.error('Choose an id without --mode')
    if opts.group and opts.mode!='frame':parser.error('--group applies to frame mode')
    active,notes=signals(q)
    if opts.mode=='usage':
        items=usage(q,opts.limit)
    elif opts.mode=='term':
        items=[dict(zh=k,en=v)for k,v in terms() if q.lower() in k.lower() or q.lower() in v.lower() or (len(k)>1 and k in q)][:opts.limit]
    else:
        bank=frames()
        if opts.group:
            if not any(p['group']==opts.group for p in bank):parser.error('Unknown group')
            bank=[p for p in bank if p['group']==opts.group]
        if opts.id:
            rows=[p for p in bank if p['id']==opts.id]
            if not rows:parser.error('Unknown frame id or group')
        else:
            group=[p for p in bank if ('method' in p)==(opts.mode=='method')]
            rows=rank(q,group,active if opts.mode=='frame' else set(),opts.limit)
        fields={}
        for binding in opts.set:
            key,sep,val=binding.partition('=')
            if not sep or not key or not val.strip() or key in fields or SLOT.search(val):
                parser.error('Use each SLOT=EN once, without nested placeholders.')
            fields[key]=val.strip()
        items=[render(p,fields) for p in rows]
        if fields and not set(fields)<=set(items[0]['slots']):parser.error('Unknown slot in --set')
    report=dict(query=q,signals=sorted(active),review=notes,
                status='candidates-only' if items else 'no-match',items=items)
    sys.stdout.buffer.write((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf8'))


if __name__=='__main__':
    main()
