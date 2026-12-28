"""Fit the Chinese concept -> English usage index against the locally collected papers."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,sys,hashlib,json,re,statistics,argparse,io
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.embed_phrases import cached
from app.vector import norm
from app.principles import principles

DIR=ROOT/'writing'
GROUPS='摘要与任务 假设与定义 数据处理 建模与求解 结果与图表 验证与比较 敏感性与不确定性 局限与建议 衔接与总结'.split()
STYLE=[
 ('谁做了什么',r'^(?:we|our)\b','句首 We 或 Our','用 We 加具体动词说明主动选择。比如拟合参数用 fit，说明检验方式用 evaluate。需要突出数据或对象时，可换它们作主语。','我们用什么方法进行预测'),
 ('先说目的再说做法',r'^(?:to (?!the |a |an |these |this |our |some )|in order to )[a-z]+\b','句首 To … 或 In order to …','前半句交代目的，主句说明动作。执行动作的主体应和目的短语的隐含主语一致。句首 to 也可能是介词，需结合原文判断。','为了检验模型'),
 ('交代假设',r'\b(?:we assume|assume[d]? that|assuming|this assumption|for simplicity)\b','we assume、assuming、for simplicity 等','把假设、适用条件和理由分开。声明简化时，说明它影响了哪一项计算。','假设保持不变'),
 ('让图表支持判断',r'\b(?:(?:fig(?:ure)?s?\.?|tables?)\s*\d+|as shown in)\b','编号图表或 as shown in','图号只告诉读者去哪里看。正文还要指出变化发生在哪组、差距有多大。','图中展示了随时间的变化'),
 ('说明对照对象',r'\b(?:compared (?:to|with)|relative to|in contrast|whereas|by contrast|versus)\b','compared with、relative to、whereas 等','先对齐基准、指标和时间范围，再写组间差异。同一个数字用 by 表示变化量，用 to 表示终值。','相比基准误差下降了'),
 ('控制论断强度',r'\b(?:may|might|could|suggests?|appear[s]? to|is consistent with)\b','may、might、could、suggest 等','把直接观察到的结果和对机制的推断分开。存在其他解释时，保留 may 或 suggest 的语气。情态动词也可表示能力。','相关并不能证明因果'),
 ('检验稳定性',r'\b(?:sensitivity|sensitive to|robustness|perturbations?|uncertainty)\b','sensitivity、robustness、uncertainty 等','交代改动哪个输入、改了多少、观察哪个输出。若只检查了有限情景，结论也应限制在这些情景内。','改变参数后排名保持不变'),
 ('把上下句接起来',r'^(?:however|therefore|consequently|moreover|furthermore|in contrast|in addition|as a result|based on)\b','句首 however、therefore、based on 等','确认两句是转折、推论还是递进，再选择连接方式。若下一问用到前一问的估计值，直接指出这个输入更清楚。','上一问的结果作为下一问的输入'),
 ('把发现转成建议',r'\b(?:we recommend|we suggest|we advise|should consider|we propose that|our recommendation)\b','we recommend、we suggest 等','建议中给出行动人和触发条件。若情景变了会推翻选择，再写一句何时复核。','向决策者提出建议')]
def read(p):return json.loads(p.read_text('utf-8-sig'))
def key(row):return row['paper'],row['page'],row['n']
def identifier(v):return hashlib.sha256(v.encode()).hexdigest()[:13]
def add_pairs(data,partial=False):
    pairs=[];seen=set()
    alts={}
    for path in sorted((DIR/'alternatives').glob('*.txt')):
        for line in path.read_text('utf-8-sig').splitlines():
            if not line.strip():continue
            en,oral,l1,a,l2,b=map(str.strip,line.split('|'))
            assert en not in alts and len({en,a,b})==3,en
            alts[en]=(re.split('[；;]',oral),[dict(label=l1,en=a),dict(label=l2,en=b)])
    for path in sorted((DIR/'patterns').glob('*.txt')):
        for i,line in enumerate(path.read_text('utf-8-sig').splitlines(),1):
            if not line.strip():continue
            try:grp,zh,en,kw,note,anchors=map(str.strip,line.split('|'))
            except ValueError:raise ValueError((path.name,i,'fields'))
            check=lambda s:set(re.findall(r'\[([^\]]+)\]',s))
            if grp not in GROUPS or check(zh)!=check(en) or not all([en,zh,note,kw,anchors]):raise ValueError((path.name,i,grp,zh,en))
            if en.lower() in seen:continue
            seen.add(en.lower())
            if partial and en not in alts:continue
            queries,variants=alts[en]
            assert len(queries)==3 and all(queries) and all(check(en)==check(x['en']) for x in variants),en
            pairs.append(dict(id='f'+identifier(en),kind='frame',group=grp,zh=zh,en=en,tags=kw,note=note,queries=queries,variants=variants,anchors=[a.strip().lower() for a in re.split('[;；]',anchors) if a.strip()]))
    bank=map(json.loads,(DIR/'source_bank.jsonl').read_text('utf8').splitlines())
    for row,a in zip(data['rows'],bank,strict=True):
        name='p'+'-'.join(map(str,key(row)))
        if a.pop('key')!=hashlib.sha256(row['en'].encode()).hexdigest():raise ValueError('原稿已更新，请重新抽取并核对句对 '+name)
        if not a.get('note'):
            a['note']='本句主要提供语境，请结合原稿阅读。' if not a['bits'] and not a.get('frame') else '借用表达时，请核对适用条件、动词时态和主谓一致。'
        pairs.append({**row,**a,'id':name,'kind':'original','tags':''})
    base={m['id']:m for f in ['catalog','extended'] for m in read(ROOT/f'methods/{f}.json')}
    for mid,n in principles().items():
        m=base[mid]
        pairs.append(dict(id='m'+mid,method=mid,kind='method',group='建模与求解',zh=n['cn'],en=n['en'],note=n['title'],tags=m['title']+' '+' '.join(m['keywords'][:5]),title=m['title']))
    assert len(set(p['id'] for p in pairs))==len(pairs)
    return pairs
def context(papers,rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r['paper']].append(r)
    styles=[]
    for name,pat,triggers,note,query in STYLE:
        reg=re.compile(pat,re.I)
        matches=[r for r in rows if reg.search(r['en'])]
        by=Counter(r['paper'] for r in matches)
        examples={}
        for r in sorted(matches,key=lambda x:abs(len(x['en'])-115)):examples.setdefault(r['paper'],r)
        styles.append(dict(name=name,triggers=triggers,note=note,query=query,sentences=len(matches),papers=len(by),hits=by,examples=list(examples.values())))
    for p in papers:
        a=grouped[p['id']]
        p['count']=len(a)
        p['median']=statistics.median(len(re.findall(r"[a-zA-Z]+(?:[-'][a-zA-Z]+)*",x['en'])) for x in a) if a else None
    return styles
def links(pairs,rows,raw,english):
    lookup=defaultdict(set)
    wanted={s for p in pairs for s in p.get('anchors',[])}
    index=defaultdict(set)
    for i,r in enumerate(rows):
        for token in set(re.findall(r'\w+',r['en'].lower())):index[token].add(i)
    for s in wanted:
        tokens=re.findall(r'\w+',s)
        candidates=min((index[x] for x in tokens),key=len) if tokens else range(len(rows))
        pat=re.compile(r'(?<!\w)'+re.escape(s)+r'(?!\w)',re.I)
        lookup[s]={i for i in candidates if pat.search(rows[i]['en'])}
    profiles=english.copy()
    for i,p in enumerate(pairs):
        if p['kind']!='frame':continue
        keys=p.pop('anchors')
        candidates=set().union(*(lookup[s] for s in keys))
        p['signals']=[{'text':s,'papers':len({rows[j]['paper'] for j in lookup[s]}),'count':len(lookup[s])} for s in keys if lookup[s]]
        if not candidates:continue
        p['support']=len({rows[j]['paper'] for j in candidates})
        ids=sorted(candidates)
        scores=raw[ids]@english[i]
        chosen={};p['refs']=[ids[int(k)] for k in np.argsort(-scores)]
        for k in np.argsort(-scores):
            j=ids[k];r=rows[j]
            # Confirm verbatim anchors in reconstructed sentences, avoiding matches across punctuation.
            found=[s for s in keys if j in lookup[s] and re.search(r'(?<!\w)'+re.escape(s)+r'(?!\w)',r['en'],re.I)]
            if not found:continue
            chosen.setdefault(r['paper'],(j,dict(**r,match=found)))
            if len(chosen)>=4:break
        if chosen:
            refs=list(chosen.values())
            p['examples']=[r for j,r in refs]
            profiles[i]=norm(.8*english[i]+.2*raw[ids].mean(0))
    return profiles
def train(pairs,rows):
    raw=cached([r['en'] for r in rows],'raw_en')
    replace=lambda text:re.sub(r'\[.*?\]','…',text)
    frames=[p for p in pairs if p['kind']=='frame']
    compact=[p for p in pairs if p['kind']!='original']
    n=len(frames);end=n+len(rows)
    basecn=cached([p['zh'].replace('[','').replace(']','') for p in compact],'phrase_cn','query')
    baseen=cached([replace(p['en']) for p in compact],'phrase_en')
    oral=cached([q for p in frames for q in p['queries']],'phrase_oral','query')
    origcn=cached([p['zh'] for p in pairs[n:end]],'source_zh','query')
    cn=np.vstack([basecn[:n],origcn,basecn[n:]])
    en=np.vstack([baseen[:n],raw,baseen[n:]])
    profiles=links(pairs,rows,raw,en)
    # Fit a regularized, centered linear alignment. Raw embeddings also contribute
    # to each reusable expression via the observed context of the English phrase.
    cx=basecn.mean(0);cy=baseen.mean(0)
    x=norm(cn-cx);y=norm(profiles-cy)
    co=oral.mean(0);o=norm(oral-co)
    weights=np.ones((len(x),1),dtype='float32')
    weights[n:end]=.045
    w=np.linalg.solve(x.T@(weights*x)+.3*(o.T@o)+.65*np.eye(x.shape[1]),x.T@(weights*y)+.3*o.T@y[:n].repeat(3,axis=0)).astype('float32')
    scores=.38*x[n:]@x[:n].T+.62*y[n:]@y[:n].T
    gs=np.asarray([p['group'] for p in frames])
    for k,p in enumerate(frames):
        if p.get('refs'):scores[p['refs'],k]+=.075
    for vec,p in zip(scores,pairs[n:]):
        if not p['group']:p['group']=frames[int(vec.argmax())]['group']
        vec[gs==p['group']]+=.035
        p['related']=[frames[int(j)]['id'] for j in np.argsort(-vec)[:5]]
    return dict(cx=cx,cy=cy,x=x,y=y,w=w,en=en,oral=o,co=co)
def run(partial=False):
    data=read(ROOT/'tmp/source_rows.json')
    rows=data['rows'];papers=data['papers']
    ps=add_pairs(data,partial)
    stats=context(papers,rows)
    if not partial:
        translated=Counter(p['paper'] for p in ps if p['kind']=='original')
        assert all(translated[p['id']]==p['count'] for p in papers)
    mat=train(ps,rows)
    orig=[p for p in ps if p['kind']=='original']
    out=dict(groups=GROUPS,styles=stats,papers=papers,pairs=ps,records=len(read(ROOT/'library/catalog.json')),count=len(rows),
             unique=len(set(r['en'] for r in rows)),extracted=sum(bool(p.get('frame') or p['bits']) for p in orig),
             bitCount=sum(len(p['bits']) for p in orig),frameCount=sum('frame' in p for p in orig),checked=sum(bool(p.get('checked')) for p in orig))
    txt=json.dumps(out,ensure_ascii=False,separators=(',',':'))
    checksum=identifier(txt)
    np.savez_compressed(DIR/'phrase_model.npz',version=checksum,**mat)
    (DIR/'phrasebook.json').write_text(txt,encoding='utf8')
    from tools.build_usage import run as build_usage
    build_usage()
    # Table is UTF-8 with BOM so it also opens directly in a Chinese Excel locale.
    with (DIR/'中英表达对照.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['类别','功能','中文','English','用法','原句论文或算法','PDF页','匹配词组或写作关键词','原句状态','可借短语及用法','替换示意·中文','替换示意·英文','原词依次为 X Y Z M N','口语问法','改写一','改写二','句对编号','关联句式编号','替换示意来源'])
        for p in ps:
            source=p.get('paper',p.get('title',''))
            info=[{'frame':'归纳句式','original':'论文原句','method':'算法讲义自编'}[p['kind']],p['group'],p['zh'],p['en'],p['note'],source,p.get('page',''),' / '.join(x['text'] for x in p.get('signals',[])) or p['tags']]
            frame=p.get('frame',{})
            info+=[('精读' if p.get('checked') else '机器初译 '+p.get('caution','')) if p.get('paper') else '',
                   '\n'.join(a+' · '+b for a,b in p.get('bits',[])),frame.get('zh',''),frame.get('en',''),' / '.join(frame.get('names',[])),
                   ' / '.join(p.get('queries',[])),*([x['label']+' · '+x['en'] for x in p.get('variants',[])] or ['','']),
                   p['id'],' / '.join(p.get('related',[])),('校译' if frame.get('edited') else '自动提取') if frame else '']
            writer.writerow([("'"+a) if isinstance(a,str) and a.lstrip().startswith(('=','+','-','@')) else a for a in info])
    print('indexed',len(rows),'pairs',Counter(p['kind'] for p in ps),'with anchor',sum(bool(x.get('examples')) for x in ps),'checksum',checksum)
if __name__=='__main__':run('--partial' in sys.argv)
