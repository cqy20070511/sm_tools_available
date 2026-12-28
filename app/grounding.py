"""Index the actual tasks and tie each to text spans, documents and observed table facts."""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import re,math,json,copy
from app.reading import normalize,STOP
from app.narrative import guide_for

def compact(s,n=130):
    t=' '.join(str(s or '').split())
    return t if len(t)<=n else t[:n-1].rstrip()+'…'

def excerpt(value,n=125):
    return '“'+compact(value,n).translate(str.maketrans('[]<>`','［］＜＞｀'))+'”'

def terms(x):
    v=normalize(str(x)).lower()
    words=set(re.findall(r'[a-z][a-z0-9]{2,}',v))-set("the and this that with each how for per use given model where problem task should based then your are from you data these which table".split())
    for fragment in re.findall('[一-鿿]{2,}',v):
        words.update(fragment[j:j+2] for j in range(len(fragment)-1))
    return words-set("数据 附件 要求 问题 已知 下列 对于 分析 结果 根据 进行 给出 如果 分别 选择 题目".split())

def match_terms(queries,content):
    tokens=terms(content)
    return len(queries & tokens)/max(len(tokens),5)**.4

def num(v):
    if isinstance(v,float):return f'{v:,.5g}'
    return compact(str(v),45)

def data_facts(table,words):
    cols=table.get('columns',[])
    def order(c):
        return (match_terms(words,c['name']),c.get('type')=='time',bool(c.get('missing')),c.get('type')=='number')
    ranked=sorted(cols,key=order,reverse=True)
    facts=[]
    for c in ranked[:8]:
        desc=[]
        lo,hi=c.get('min'),c.get('max')
        if lo is not None and hi is not None:
            desc.append(f'从 {num(lo)} 到 {num(hi)}')
        elif c.get('unique') is not None:desc.append(f"有 {c['unique']} 个不同取值")
        if c.get('missing'):desc.append(f"缺 {c['missing']} 项")
        if desc:facts.append(f"「{c['name']}」"+'，'.join(desc))
    samples=table.get('sample',[])
    units=[c['name'] for c in cols if c.get('type') in ('time','id','category')][:3]
    numeric=[c['name'] for c in ranked if c.get('type')=='number'][:4]
    identifiers=list(dict.fromkeys(units+numeric))[:6] or [c['name'] for c in cols[:5]]
    def describe(row):
        return '，'.join(k+'='+('空白' if row.get(k) in (None,'') else num(row[k])) for k in identifiers)
    missing=next((row for row in samples if any(row.get(c) in (None,'') for c in numeric)),None)
    zero=next((row for row in samples if any(row.get(c)==0 and (not missing or missing.get(c) in (None,'')) for c in numeric)),None)
    contrast=''
    if missing and zero:
        shared=next((c for c in numeric if missing.get(c) in (None,'') and zero.get(c)==0),None)
        if shared:
            contrast=f'「{shared}」这一列同时存在空白和实测的零。看两行原始记录，{describe(missing)}。另一行是 {describe(zero)}。先查空白是没有观测机会还是漏记，直接填零会把两种情况混为一谈。'
    elif missing:contrast='样本里有一行 '+describe(missing)+'。核实缺测原因后再决定是否纳入分母。'
    return facts,contrast

def data_context(profiles,query):
    words=terms(query)
    ranked=[]
    for fi,f in enumerate(profiles):
        name=f['name'];base=Path(name).name.lower()
        mentioned=base in query.lower() or (len(Path(base).stem)>=3 and Path(base).stem in query.lower())
        prior=(30 if mentioned else 0)+match_terms(words,name)
        if f['kind'] in ('error','unsupported','archive'):continue
        for table in f.get('tables',[]):
            if table.get('role')!='data':continue
            cols=table['columns']
            score=prior+match_terms(words,table['name']+' '+' '.join(c['name'] for c in cols))
            facts,contrast=data_facts(table,words)
            title=f"{name} 的「{table['name']}」" if len(f['tables'])>1 else name
            scope='已扫描' if table.get('truncated') else '有'
            text=f"{title} {scope} {table['rows']} 行"+('，'+'，'.join(facts[:3]) if facts else '')+'。'
            if contrast:text+=contrast
            if f.get('joins'):
                best=next((j for j in f['joins'] if j.get('table')==table['name']),None)
                if best:text+=f"与 {best['other_file']} 可以先核对「{best['column']}」和「{best['other_column']}」是否指同一对象。{best.get('note','')}"
            col_info=[f"{c['name']}({c.get('type','')}{' '+str(c['unit']) if c.get('unit') else ''})" for c in cols[:30]]
            head='字段 '+'、'.join(col_info)+'。'
            sample=json.dumps(table.get('sample',[])[:4],ensure_ascii=False,default=str)[:680]
            ranked.append((score,fi,text,head+' '.join(facts[:8])+'。\n部分原始行 '+sample))
        if f.get('passages'):
            rel=sorted(((match_terms(words,line),j,line) for j,line in enumerate(f['passages']) if len(line)>9),key=lambda p:(-p[0],p[1]))
            if rel:
                score=prior+rel[0][0]
                focus=' '.join(compact(line,230) for _,_,line in rel[:5])
                msg='在 '+name+' 中可核对'+excerpt(rel[0][2],180)+'。'
                ranked.append((score,fi,msg,focus))
    ranked.sort(key=lambda a:-a[0])
    unique=[];rest=[];seen=set()
    for score,fi,msg,ctx in ranked:
        entry={'name':profiles[fi]['name'],'fact':msg,'source':ctx,'strength':round(score,2)}
        (rest if fi in seen else unique).append(entry)
        seen.add(fi)
    return sorted(unique[:3]+rest[:2],key=lambda z:-z['strength'])[:4]

def annex(text,rows):
    # The historical classifier deliberately stops before appendices. Preserve material
    # excluded from classification as a searchable, separately labelled source.
    indexed={(r['page'],r['line']) for r in rows}
    passages=[];active=False
    for page,section in enumerate(normalize(text).split('\f'),1):
        for line,value in enumerate(section.splitlines(),1):
            s=' '.join(value.split())
            if not s:continue
            if STOP.search(s) and (page>1 or line>8 or 'Director' in s) and (page,line) not in indexed:active=True
            if active:passages.append(f'[第{page}页 L{line}] '+s[:420])
    return passages[:700]

def raw_ids(ids):
    out=[]
    for x in ids:
        if re.fullmatch(r'R\d+',x):
            i=int(x[1:])
            if out and out[-1][-1]==i-1:out[-1].append(i)
            else:out.append([i])
    return '、'.join('R'+str(g[0])+('–R'+str(g[-1]) if len(g)>1 else '') for g in out)

def evidence(info):
    rows={r['id']:r for r in info['rows']}
    split=info['structure']
    lines=['# 逐问查证附册','','## 按原题核对每一问','']
    for i,q in enumerate(split['questions']):
        lines+=['### '+q['label'],'']
        for rid in q['ids']:
            if rid in rows:lines+=[f"- p.{rows[rid]['page']} · {rid}　"+rows[rid]['text']]
        if i<len(info['guide']['parts']):
            p=info['guide']['parts'][i]
            if p.get('refs'):lines+=['','连同这些原文一起读　'+p['refs']]
        lines+=['']
    for name,key in [('数据与条件','constraints'),('单独交付的材料','delivery'),('附录与测试说明','appendix'),('格式要求','format')]:
        if split.get(key):
            lines+=['## '+name,'']+['- '+k+'　'+rows[k]['text'] for k in split[key] if k in rows]+['']
    if info.get('profiles'):
        lines+=['## 附件核查','']
        for f in info['profiles']:
            lines+=['### '+f['name'],'',f['summary'],'']+['- '+z for z in f.get('warnings',[])]+['']
            for tbl in f['tables']:
                lines+=['#### '+tbl['name']+'　'+str(tbl['rows'])+' 行','']
                for c in tbl['columns']:
                    lines+=['- '+c['name']+'　'+c.get('type','')+'　缺失 '+str(c.get('missing',''))+'　'+('范围 '+num(c['min'])+' 至 '+num(c.get('max')) if c.get('min') is not None else '')]
                lines+=['']
            for para in f.get('passages',[]):lines+=['> '+para.replace('\n','\n> '),'']
    if info.get('source_tail'):lines+=['## 提取的题末补充材料','']+info['source_tail']
    lines+=['','## 原题索引','']+['- '+r['id']+'　'+r['text'] for r in rows.values()]
    return '\n'.join(lines)+'\n'
