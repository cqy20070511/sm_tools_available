"""Historical retrieval + two sets of supervised kernel ridge scores. No pickle or code execution."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np,re,json,unicodedata,os
from scipy import sparse
from sklearn.feature_extraction.text import HashingVectorizer
from app.reading import ROOT,training_text
from app.vector import norm,multi_embed
CORPUS=ROOT/'corpus'
# General task language. A single physical object can be relevant to several tasks.
CUES={
'optimize':('约束优化与资源配置','optim|minimum|maximum|minimi|maximi|efficient|schedul|objective function|least cost|budget|capacit|allocate|as few|lowest cost|trade.?off|configuration|选址|分配|最小|最大|优化|最优|调度|限额|排程|预算|路径规划'),
'simulate':('机理与动态仿真','dynamic|differential equation|continuous.time|process|simulate|rate of|evolve|changes? (over|in) time|evolution|temperature|velocity|motion|population|depletion|power|energy|flow|energy balance|仿真|机理|动力学|方程|随时间|演化|种群|温度|能量|流量|连续时间|电量'),
'estimate':('参数估计与反演','estimat|infer|unknown|not (?:available|observed)|measurements?|how much|reconstruct|parameter|evidence|observations?|identif[yia]|determine (?:the )?(?:size|amount|number)|uncertainty|估计|反推|反演|测量|估算|未知|推断|不可观测|辨识|校准'),
'predict':('预测与不确定性','forecast|predict|future|projection|years? (from|into)|next (?:[0-9]+ |year)|trend|in .* years|historical|backtest|time series|will (?:be|change)|预测|趋势|未来|历史|时间序列|外推|置信区间|回测'),
'compare':('多指标比较与评价','compare|contrast|relative|evaluate|metric|assess|criteria|rank|index|rating|score|which (?:of|one)|best|different (?:options|approaches)|评价|比较|衡量|权重|排名|指标|排序|打分|评估|名次'),
'network':('网络结构与路径','network|traffic|transport|graph |links?|nodes?|edges?|stations?|cities|routes?|road|path|channel|connections?|interconnected|reachability|传播|网络|路径|交通|连接|道路|图论|节点|边权|网络流|航线|可达性'),
'policy':('干预决策与政策沟通','polic(y|ies)|stakeholder|initiative|leaders?|decision.maker|societ|advis|programs?|recommendation|govern|countries|equity|recommend |measures to|communities|regulat|rights|institution|incentives?|策略|决策|政策|利益相关|管理|建议|政府|干预|公平|预算|监管'),
'classify':('分类、识别与阈值','classif|prioritiz.*report|detect|misidentif|false (?:positive|negative)|accurac|distinguish|label|categorize|categories|类别|分类|辨别|检测|识别|误判|阈值|误报|漏报'),
'spatial':('空间分布与覆盖','spatial|geograph|locations?|map |region|coast|boundar|landscape|geometric|coverage|where|area|terrain|地理|空间|地域|经纬度|地图|覆盖|边界|分布位置|区域|热点')
}
TAGS=list(CUES)
def load(path,default=None):
    f=ROOT/path
    return json.loads(f.read_text('utf-8-sig')) if f.exists() else default
def cases():
    raw=(CORPUS/'lessons.txt').read_text('utf-8-sig')
    lessons={}
    for line in raw.splitlines():
        if not line.strip():continue
        k,name,tags,methods,hint=line.split('|')
        assert k not in lessons,k
        lessons[k]=dict(name=name,tags=tags.split(),methods=methods.split(),hint=hint)
    return [{**p,**lessons[p['id']]} for p in load('corpus/problems.json')]
def read_case(key):
    if not re.fullmatch(r'(?:19|20)\d\d[A-FYZ]',key):raise ValueError('题号格式应类似 2026A。')
    p=CORPUS/'text'/f'{key}.txt'
    if not p.exists():raise ValueError('本地未收录这道赛题。')
    return p.read_text('utf-8-sig')
def _stem(s):
    return re.sub(r'[\s\-_‐–—./]+',' ',unicodedata.normalize('NFKC',s).lower()).strip()
def cue_hits(t):
    return {k:list(dict.fromkeys(re.findall(r'(?:'+p+r')',t.lower(),re.I))) for k,(_,p) in CUES.items()}
def cue_vector(texts):
    return np.array([[min(1,len(matches)/3) for matches in cue_hits(t).values()] for t in texts])
def method_hits(t,methods):
    s=' '+_stem(t)+' '
    matches={}
    for m in methods:
        matches[m['id']]=[]
        for kw in m['keywords']:
            k=_stem(kw)
            if not k:continue
            if re.search(r'[a-z]',k):found=re.search(r'\b'+re.escape(k)+r'(?:s|es|ing|ed)?\b',s)
            else:found=k in s
            if found:matches[m['id']].append(kw)
    return matches
def words(texts):
    return HashingVectorizer(n_features=2**17,alternate_sign=False,ngram_range=(1,2),stop_words='english',norm='l2',binary=True).transform(texts)
def hot(rows,key,labels):
    return np.array([[float(i in p[key]) for i in labels] for p in rows])
def fit(x,v,c,y,lam,mix):
    # Train one kernel ridge regressor per label. Center dense embeddings on training data only.
    center=v.mean(0);e=norm(v-center)
    means=y.mean(0)
    gram=mix*(e@e.T)+(1-mix)*(x@x.T).toarray()+.23*(c@c.T)
    a=np.linalg.solve(gram+lam*np.eye(len(y)),y-means)
    return dict(e=e,center=center,c=c,means=means,coeff=a,mix=mix,lam=lam)
def score(model,testx,testv,testc,trainx):
    e=norm(testv-model['center'])
    dense=e@model['e'].T
    lexical=(testx@trainx.T).toarray()
    gram=model['mix']*dense+(1-model['mix'])*lexical+.23*(testc@model['c'].T)
    pred=gram@model['coeff']+model['means']
    return pred,.65*dense+.28*lexical+.07*(norm(testc)@norm(model['c']).T)
def zscore(a):
    return (a-a.mean(axis=1,keepdims=True))/np.maximum(.0001,a.std(axis=1,keepdims=True))
def blend(pred,rows,v,method_vectors,methods,weight=.22):
    tag=pred[:,:len(TAGS)] + .17*cue_vector(rows)
    hits=[method_hits(t,methods) for t in rows]
    bonuses=np.array([[min(1.5,len(lst)**.7) for lst in h.values()] for h in hits])
    sem=v@method_vectors.T
    sims=zscore(sem)
    method=pred[:,len(TAGS):]+weight*bonuses+.046*sims
    return tag,method
def order(row):
    return np.argsort(-row,kind='stable')
class Recommender:
    def __init__(self):
        self.cases=cases()
        self.methods=load('methods/catalog.json')
        self.index={p['id']:i for i,p in enumerate(self.cases)}
        self.features=dict(np.load(CORPUS/'ranker.npz',allow_pickle=False))
        self.lex=sparse.load_npz(CORPUS/'terms.npz')
        self.full_vectors=self.features['full_vectors']
        self.method_vectors=self.features['method_vectors']
        if self.features['keys'].tolist()!=list(self.index) or self.features['method_ids'].tolist()!=[m['id'] for m in self.methods]:
            raise RuntimeError("题库或算法顺序与模型不一致，请运行 tools/train.py。")
    def analyze(self,text,key=None):
        known=self.index.get(key)
        body=training_text(text)
        v=self.full_vectors[known:known+1] if known is not None else multi_embed(body)[None,:]
        h=cue_hits(body)
        pred,sim=score(self.features,words([body]),v,cue_vector([body]),self.lex)
        tag,method=blend(pred,[body],v,self.method_vectors,self.methods,float(self.features['weight']))
        tags=order(tag[0]);meth=order(method[0]);similar=order(sim[0]);match=method_hits(body,self.methods)
        ref=self.cases[known] if known is not None else None
        def uniq(a):return list(dict.fromkeys(a))
        names=[i['id'] for i in self.methods]
        picks=uniq((ref['methods'] if ref else [])+[names[i] for i in meth])
        tnames=uniq((ref['tags'] if ref else [])+[TAGS[i] for i in tags])
        # Associate examples with matching labels only when the link is real.
        examples=[{**self.cases[i],"similarity":round(float(sim[0][i]),4)} for i in similar if i!=known]
        result=[]
        for m in picks:
            j=names.index(m)
            related=next((q['id'] for q in examples[:15] if m in q['methods']),None)
            result.append(dict(id=m,why=match[m],historical=bool(ref and m in ref['methods']),related=related,score=round(float(method[0][j]),4)))
        return dict(case=ref,tags=[dict(id=t,title=CUES[t][0],matches=h[t][:6],historical=bool(ref and t in ref['tags']),score=round(float(tag[0][TAGS.index(t)]),4)) for t in tnames],
            methods=result,neighbors=examples[:8],low_evidence=(not any(match.values()) and float(sim[0][similar[0]])<.27))
@lru_cache(maxsize=1)
def recommender():return Recommender()
