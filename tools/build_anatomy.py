"""Derive non-reconstructive structural indexes, never copying text, images or files into the app.
Run locally on the private PDF corpus. Releases use the prebuilt JSON under library.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
import os
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / 'library'
FIG = LIB / 'output/figure-study'
CACHE = LIB / 'tmp/anatomy'
INDEX = LIB / 'anatomy-index.json'


def read(path):
    return json.loads(path.read_text('utf-8-sig'))


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':'))


def file_for(p):
    if p.get('local_path'):
        return ROOT / p['local_path']
    return FIG / 'papers' / (p['id'] + '.pdf')


def extract(p):
    import pymupdf as pdf
    pdf.TOOLS.mupdf_display_errors(False)
    pdf.TOOLS.mupdf_display_warnings(False)
    path = file_for(p)
    cache = CACHE / (p['id'] + '.gz')
    if cache.exists() and cache.stat().st_mtime >= path.stat().st_mtime:
        return
    pages = []
    with pdf.open(path) as doc:
        for page in doc:
            rows=[]
            for block in page.get_text('dict', flags=pdf.TEXTFLAGS_DICT & ~pdf.TEXT_PRESERVE_IMAGES, sort=True)['blocks']:
                for line in block.get('lines', []):
                    spans=line['spans']
                    if not spans: continue
                    label=unicodedata.normalize('NFKC', ''.join(x['text'] for x in spans))
                    label=' '.join(label.replace('\xad','').split())
                    if not label: continue
                    size=max(spans,key=lambda x:len(x['text']))
                    x,y,u,v=line['bbox']
                    rows.append([round(y/page.rect.height*1000),round(v/page.rect.height*1000),
                                 round(size['size'],1),int(bool(size['flags']&16)),label])
            pages.append(rows)
    cache.write_bytes(gzip.compress(compact(pages).encode('utf-8'), compresslevel=2,mtime=0))


def load_cache(p):
    return json.loads(gzip.decompress((CACHE / (p['id']+'.gz')).read_bytes()))


# A hit points to a term in context, never proof that the authors used the method.
METHODS = {
'ode': r'ordinary differential equations?|ODEs?|常微分方程',
'pde': r'partial differential equations?|PDEs?|finite difference method|偏微分方程|有限差分',
'monte_carlo': r'monte\s*carlo|蒙特卡[罗洛]',
'markov': r'markov (?:chains?|process|models?|transition)|马尔[科可]夫',
'agent_based': r'agent based|multi agent|ABM|智能体',
'system_dynamics': r'system dynamics|stock and flow|系统动力学',
'queue': r'queu(?:e?ing|e) models?|queueing theory|queuing theory|discrete event simulation|排队论',
'lp': r'linear (?:programming|optimization)|simplex method|线性规划',
'milp': r'mixed integer|integer linear programming|MILP|整数规划',
'nonlinear': r'non ?linear (?:programming|optimization)|非线性规划',
'multiobjective': r'multi ?objective|pareto front(?:ier)?|pareto optimal\w*|多目标|帕累托',
'heuristic': r'2 opt|two opt|local search|heuristic (?:algorithm|search)|启发式搜索',
'dynamic_programming': r'dynamic programming|bellman equation|动态规划',
'shortest_path': r'shortest paths?|最短路径|最短路',
'flow': r'min(?:imum)? cost (?:network )?flow|最小费用流',
'facility': r'facility location|p median|设施选址',
'network': r'(?:degree|closeness|eigenvector|betweenness|network) centrality|中心性',
'regression': r'(?:multiple|multivariate|multivariable) (?:linear )?regression|多元(?:线性)?回归',
'glm': r'poisson regression|generalized linear model|泊松回归|广义线性',
'mixed_effects': r'(?:mixed|random) effects? model|mixed linear models?|混合效应',
'tree': r'decision tree|regression tree|classification tree|决策树',
'clustering': r'clustering|cluster analysis|聚类',
'pca': r'principal component|PCA|主成分',
'time_series': r'time series|rolling forecast|backtesting|时间序列',
'state_space': r'state space models?|状态空间模型',
'survival': r'survival analysis|kaplan meier|cox proportional hazards|生存分析',
'bayesian': r'bayes(?:ian)? (?:theorem|rule|inference|update|updating|analysis|estimation|model)|bayes.s theorem|贝叶斯',
'bootstrap': r'bootstrap(?:ping)?|自助法',
'causal': r'difference(?:s)? in difference(?:s)?|causal inference|双重差分|因果推断',
'ahp': r'analytic(?:al)? hierarchy process|AHP|层次分析',
'entropy': r'entropy (?:based )?weight(?:ing)?|熵权',
'topsis': r'TOPSIS|逼近理想解',
'fuzzy': r'fuzzy (?:set|logic|comprehensive|evaluation|mathematics|membership)|模糊综合',
'game_theory': r'game theory|nash equilibri\w+|博弈|纳什均衡',
'robust': r'robust optimization|robust counterpart|鲁棒优化',
'sensitivity': r'sensitivity (?:analysis|analyses|tests?|of (?:our|the) model)|敏感性分析|灵敏度分析',
'spatial': r'spatial autocorrelation|moran.s i|莫兰指数|空间自相关',
'simulation_optimization': r'simulation (?:based )?optimization|仿真优化',
'inverse': r'non ?linear least squares|inverse problems?|parameter inversion|非线性最小二乘|参数反演',
'interpolation': r'PCHIP|piecewise cubic hermite|保形插值',
'hypothesis': r'permutation tests?|randomization tests?|置换检验',
'ranking': r'bradley terry',
'route': r'vehicle routing|CVRP|VRP|车辆路径',
'grey': r'gr[ae]y (?:forecast\w*|prediction|model)|gm\s*\(\s*1,\s*1\)|灰色预测',
'logistic': r'logistic regression|logit model|逻辑回归',
'ols': r'ordinary least squares?|OLS|simple linear regression|一元线性回归|普通最小二乘',
'curve_fit': r'curve fitting|curve fit|non ?linear regression|曲线拟合',
'cubic_spline': r'cubic splines?|三次样条',
'smoothing_spline': r'smoothing splines?|平滑样条',
'ridge': r'ridge regression|岭回归',
'lasso': r'lasso(?: regression)?|套索回归',
'knn': r'k nearest neighbou?rs?|KNN|K 近邻',
'svm': r'support vector (?:machine|regression)|SVM|SVR|支持向量',
'random_forest': r'random forests?|随机森林',
'xgboost': r'XGBoost|gradient boost(?:ing|ed) (?:decision )?trees?|梯度提升树',
'kmeans': r'k means|kmeans|K 均值',
'dbscan': r'DBSCAN|密度聚类',
'mlp': r'multi ?layer perceptrons?|MLP|多层感知',
'lstm': r'long short term memory|LSTM|长短期记忆',
'arima': r'S?ARIMA(?:X)?|autoregressive integrated moving average',
'ets': r'exponential smoothing|holt winters|指数平滑',
'prophet': r'prophet model|facebook prophet|prophet algorithm',
'kalman': r'kalman filter(?:ing)?|卡尔曼',
'did': r'difference(?:s)? in difference(?:s)?|双重差分',
'gpr': r'gaussian process regression|高斯过程回归',
'mm1': r'm\s*/\s*m\s*/\s*1',
'mmc': r'm\s*/\s*m\s*/\s*(?:c|s|k|[2-9]\d*)|erlang c',
'lagrange': r'lagrange multipliers?|karush kuhn tucker|KKT conditions?|拉格朗日乘子',
'ga': r'genetic algorithms?|genetic optimization|遗传算法',
'simulated_annealing': r'simulated annealing|模拟退火',
'pso': r'particle swarm|PSO|粒子群',
'aco': r'ant colony|蚁群',
'nsga2': r'NSGA ?(?:II|2)|non ?dominated sorting genetic|非支配排序遗传',
'bayes_opt': r'bayesian optimi[sz]ation|贝叶斯优化',
'dea': r'data envelopment analysis|DEA models?|数据包络',
'vikor': r'VIKOR',
'critic': r'CRITIC (?:method|weight\w*|model|algorithm)',
'gra': r'gr[ae]y (?:correlation|relational|relation) analysis|灰色关联',
'dijkstra': r'Dijkstra|迪杰斯特拉',
'floyd_warshall': r'floyd(?: warshall)? algorithm|floyd warshall|弗洛伊德',
'max_flow': r'max(?:imum)? flow|minimum cut|最大流|最小割',
'sobol': r'sobol(?:.s)? (?:sensitivity|index|indices|method|analysis|sequence)',
'morris': r'morris (?:screening|method|elementary|sensitivity|analysis)',
'wls': r'weighted least squares?|加权最小二乘',
'naive_bayes': r'na[iï]ve bayes|朴素贝叶斯',
}
HEADINGS={
'contents':r'^(?:table of )?contents?$|^目录',
'ai':r'(?:report on )?(?:use of ai|ai use|use of artificial intelligence)|ai usage|AI 使用',
'appendix':r'^appendi(?:x|ces)|附录',
'ref':r'^(?:reference[s]?|works cited|bibliography|sources cited|citations?|literature cited)\b|参考文献',
'memo':r'memorandum|\bmemo\b|letter to|^letter$|备忘录|致.*信',
'limits':r'strength|weakness|limitation|shortcoming|advantages? and|pros and cons|further (?:research|work|improvement)|future work|disadvantages?|优缺点|局限',
'sensitivity':r'sensitiv|sensibility analysis|robustness|敏感性|灵敏度|鲁棒性',
'validation':r'validat|(?:verif|evaluat|test)\w* (?:of )?(?:the |our )?models?|model (?:evaluat|test|verif|assess|check)|error analysis|accuracy analysis|goodness of fit|模型检验|模型验证|误差分析|模型评价',
'notation':r'notation|symbol|terminology|nomenclature|variable definition|符号|变量定义',
'assume':r'assum|hypothes[ie]s|假设',
'data':r'data (?:collection|source|process|prepar|analysis|acquisition|clean|preprocess|description|gather|extract)|parameter (?:determination|setting|estimat)|数据|参数估计',
'intro':r'introduction|background|restatement|restate|understanding of the problem|problem (?:statement|description|analysis)|our work|problem overview|问题重述|背景|问题分析|引言',
'summary':r'^summary(?: sheet)?$|^abstract|^摘要',
'conclusion':r'conclus|recommendations?|policy (?:advice|suggestion)|discussion|建议|结论',
'model':r'\b(?:models?|modeling|modelling|problems? [1-9]|task [1-9]|part [1-9]|question [1-9]|solution|approach|analysis|simulation|estimation|results?|prediction|optimization|algorithm)\b|模型|问题[一二三四1234]|求解',
}
# These trace writing moves to specific pages. They are not inferred section boundaries.
CLUES={
'aim':r'(?:our|the) (?:aim|goal|objective|task|purpose) (?:is|was)|we (?:aim|seek|are asked|are required|attempt|need) to|required to|our (?:first|second|third) task|问题要求|本文旨在',
'premise':r'we (?:also )?(?:assume|suppose|hypothesize)|assumption \d|is assumed (?:to|that)|assuming that|我们假设|假定|假设[一二三四1234]',
'basis':r'justification|reasonable (?:because|since|as)|this assumption|for simplicity|in order to simplify|simplifying assumption|合理性|为了简化',
'definition':r'we (?:denote|define|let)|(?:is|are) (?:defined|denoted) as|where [a-z] (?:is|represents|denotes)|定义为|表示为',
'dataSource':r'(?:data|dataset) (?:[a-z]+ ){0,3}(?:from|provided|collected|published|obtained|source)|provided (?:data|dataset)|was obtained from|according to (?:the )?(?:data|report)|数据来源|题目提供|数据来自',
'clean':r'missing (?:data|values?)|outliers?|normaliz\w* (?:the )?data|data cleaning|remove (?:the )?outliers?|interpolat\w*|缺失值|异常值|归一化',
'calibrate':r'(?:estimat\w*|determin\w*|fit\w*|calibrat\w*) (?:of |the |our )*(?:parameters?|coefficients?)|parameter (?:values?|estimat\w*|calibration|setting)|(?:parameters?|coefficients?) (?:are |were )?(?:obtained|fitted|estimated)|参数估计|参数标定',
'build':r'we (?:build|establish|develop|construct|propose|formulate|use|adopt) (?:a |the |our )?(?:[a-z]+ ){0,4}(?:models?|equations?|algorithms?)|objective function|subject to (?:the )?constraints?|目标函数|约束条件|建立.*?模型',
'bridge':r'(?:using|based on|according to|from|given) (?:the |our )?(?:results?|conclusions?|findings?|outputs?|solutions?|estimates?) (?:from|of|in|obtained|above)|(?:result|output|input|obtained|calculated|determined) (?:of |from |in |for |by |as |the |our )*(?:previous|above|model [1234i]|problem [1234]|part [1234])|as (?:the |an )?input (?:for|to|of)|previous (?:model|section|task|results?|part)|基于上述|上一问|前一问|作为.*?输入',
'number':r'(?:\d+(?:\.\d+)?\s*%|[$€]\s*[0-9]|(?:increase|decrease|improvement|reduction) (?:of|by) \d+)',
'plot':r'(?:as |can be )?(?:shown|illustrated|depicted|seen|presented) in (?:the )?(?:fig|table|plot)|(?:fig(?:ure)?\.?|table) \d+[a-z]? (?:shows?|indicates?|illustrates?|presents?|describes?)|如图|如表|由图|由表',
'baseline':r'baseline|benchmark|compared (?:to|with)|compar(?:e|ing) (?:the |our )?(?:prediction|method|model|result)|comparison (?:between|with|of)|对照组|相比|基准模型',
'holdout':r'cross validation|hold out|held out|training (?:set|data)|test(?:ing)? (?:set|data)|out of sample|validation set|backtest\w*|训练集|测试集|交叉验证',
'error':r'mean (?:square|absolute)|root mean|RMSE|MAE|MAPE|R squared|R2\s*=|absolute error|relative error|prediction error|误差|均方根',
'interval':r'prediction interval|confidence (?:interval|level|bounds?)|credible interval|standard error|confidence band|置信区间|预测区间',
'perturb':r'perturb\w*|vary(?:ing)? (?:the |a )?(?:value|parameter|weight)|chang\w* (?:the |a |of |in )*(?:parameter|weight)|(?:vary|increase|decrease|change)\w* (?:by |of )?\d+(?:\.\d+)?\s*%|参数变化|扰动',
'converge':r'converg\w*|iteration(?:s)?|stopping (?:criterion|condition)|termination criterion|收敛|迭代',
'limit':r'limitation of|weakness|shortcoming|does not (?:consider|account)|limited by|may not (?:be|apply|hold)|fail(?:s|ed)? to (?:consider|account)|further research|future work|局限性|不足之处',
'advice':r'we (?:recommend|suggest|advise|conclude)|it is recommended|in conclusion|our recommendations?|我们建议|综上所述',
}

def patterns(d):
    # Letters only, so Chinese hits don't depend on surrounding boundaries.
    return {key:re.compile('(?<![a-z])(?:'+pat+')(?![a-z])',re.I) for key,pat in d.items()}

RX_HEAD={k:re.compile(pat,re.I) for k,pat in HEADINGS.items()}
RX_METHODS=patterns(METHODS)
RX_CLUES=patterns(CLUES)
HEAD_NUM=re.compile(r'^(?:(?:section|chapter)\s*)?(?:\d{1,2}(?:\.\d{1,2}){0,3}\.?|[IVX]{1,5}\.?(?=\s))\s*(?=[a-zA-Z一-鿿])',re.I)
DASH=re.compile('[‐‑‒–—−-]')
HEADER=re.compile(r'^(?:team(?: control)?\s*(?:#|number|no\.?)?\s*\d+|page \d+ (?:of|/)|problem chosen|MCM/ICM|team control number|\d{1,8}\s*$)',re.I)


def normalize(s):
    return ' '.join(DASH.sub(' ',s).split())


def role_of(line,normal,ocr):
    y,v,pt,bold,text=line
    if len(text)>96 or len(text)<3 or text.endswith(('.',',',';')) or y<24 or y>965 or re.match(r'^(figure|table|fig\.)\s*\d',text,re.I):return
    if not ocr and (re.search(r'[.!?]\s+[A-Z]|[:;]\s+\w.{12}|[%$]',HEAD_NUM.sub('',text)) or len(text.split())>13):return
    numbered=bool(HEAD_NUM.match(text))
    label=normalize(HEAD_NUM.sub('',text).strip(' \t.:()—-'))
    if not (ocr or bold or numbered or pt>=normal*1.08 or len(label)<35):return
    if not (ocr or bold or numbered or pt>=normal*1.08) and len(label.split())>3:return
    for key,rx in RX_HEAD.items():
        if rx.search(label):
            if key=='summary' and y>600:return
            if key=='ref' and len(label)>42:return
            if key=='model' and not (ocr or numbered or bold or pt>=normal*1.08):return
            return key


def analyze(p):
    pid=p['id']
    pages=load_cache(p)
    ocrfile=CACHE/'ocr'/(pid+'.gz')
    ocr=json.loads(gzip.decompress(ocrfile.read_bytes())) if ocrfile.is_file() else {}
    layout=LIB/'tmp/atlas/scan'/(pid+'.json')
    scan=read(layout) if layout.is_file() else []
    out={'pages':len(pages),'read':0,'ocr':[], 'heads':{}, 'clues':defaultdict(list),'methods':defaultdict(list),'tables':[]}
    seen_intro=False
    tail=False
    font=Counter(x[2] for page in pages for x in page if len(x[-1])>38)
    normal=font.most_common(1)[0][0] if font else 11
    for n,lines in enumerate(pages,1):
        clean=[r for r in lines if not HEADER.search(r[-1])]
        text=' '.join(row[-1]for row in clean)
        is_read=len(re.findall('[a-zA-Z]{3,}|[一-鿿]',text))>=20
        if is_read:out['read']+=1
        use_ocr=not is_read and bool(ocr.get(str(n-1)))
        if use_ocr:
            clean=ocr[str(n-1)]
            text=' '.join(row[-1] for row in clean)
            out['ocr'].append(n)
        regions=scan[n-1]['blocks'] if n<=len(scan) else []
        toc=bool(n<=6 and (any(k==5 and conf>.56 and v-y>280 for k,conf,x,y,u,v in regions)
            or re.search(r'(?:^|\s)(?:table of )?contents\b|目录', text[:90],re.I)
            or sum(bool(re.search(r'\.\s*\.\s*\.',r[-1]))for r in clean)>5))
        heads=[]
        if toc:
            heads=['contents']
        else:
            if n<=2 and not seen_intro and (any(k==4 and conf>.46 for k,conf,*_ in regions) or re.search(r'\bsummary\b|\babstract\b|摘要',text[:600],re.I)):
                heads=['summary']
            for row in clean:
                h=role_of(row,normal,use_ocr)
                if h is None or h=='contents' or h in heads:continue
                if n==1 and heads==['summary'] and h!='summary':continue
                if h=='summary' and n>2:h='conclusion'
                if h in ('appendix','ai','ref') and n<.45*len(pages):continue
                if h=='intro' and n>max(9,.6*len(pages)):continue
                if h=='intro':seen_intro=True
                if len(heads)<5:heads.append(h)
                if h=='sensitivity' and RX_HEAD['validation'].search(row[-1]) and 'validation' not in heads:heads.append('validation')
            if 'ai' in heads:heads=['ai']
        if heads:out['heads'][n]=heads
        # Avoid spurious hits on reference lists, contents pages and AI logs.
        if any(x in heads for x in ('ref','ai','appendix')):tail=True
        if toc or tail or not (is_read or use_ocr):continue
        text=normalize(' '.join(r[-1] for r in clean if 42<=r[0]<=955))
        for k,rx in RX_METHODS.items():
            if rx.search(text):out['methods'][k].append(n)
        if is_read:
            for k,rx in RX_CLUES.items():
                if rx.search(text):out['clues'][k].append(n)
            if re.search(r'(?:^|\s)Table\s+\d+\s*[:.\-]|表\s*\d+',text):out['tables'].append(n)
    return pid,out


def publish(records,local,workers):
    expected={r['id']for r in records if r['access'] in {'author_local','filename_index'}}
    missing=expected-{p['id']for p in local}
    if missing:raise SystemExit(f'{len(missing)} PDFs absent. Refusing to overwrite the complete release index.')
    with ProcessPoolExecutor(workers) as pool:
        docs={}
        for i,(pid,doc) in enumerate(pool.map(analyze,local),1):
            docs[pid]=doc
            if i%100==0:print('indexed',i,flush=True)
    figs=read(FIG/'index.json') if (FIG/'index.json').is_file() else {'items':[], 'kinds':{}}
    external={}
    for r in figs['items']:
        if r['id'] in docs:
            suffix=r['file'][len(r['id'])+1:]
            docs[r['id']].setdefault('figures',[]).append([r['page'],r['kind'],suffix,2 if r.get('linkOnly') else int(bool(r.get('review')))])
        elif r.get('linkOnly'):
            external.setdefault(r['id'],[]).append([r['page'],r['kind'],r['file'][len(r['id'])+1:],2])
    for pid,o in docs.items():
        if 'figures'in o:o['figures'].sort()
    INDEX.write_text(compact({'schema':1,'papers':docs,'external':external,'kinds':{k:v['name']for k,v in figs['kinds'].items()}})+'\n',encoding='utf8')
    print(len(docs), 'documents',sum(o['pages']for o in docs.values()),'pages',
          sum(bool(o['ocr'])for o in docs.values()),'with OCR',INDEX.stat().st_size,'bytes')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache-only',action='store_true')
    parser.add_argument('--workers',type=int,default=min(os.cpu_count() or 1,6))
    args=parser.parse_args()
    records=read(LIB / 'catalog.json')
    local=[p for p in records if file_for(p).is_file()]
    if not local:
        parser.error('No local papers. Keep the packaged index. Run extraction with a local reading corpus.')
    CACHE.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(args.workers) as pool:
        for i,_ in enumerate(pool.map(extract, local),1):
            if i%100==0:print(i,flush=True)
    if not args.cache_only:
        publish(records,local,args.workers)


if __name__=='__main__':
    main()
