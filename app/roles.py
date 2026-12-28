"""Learn document roles from past questions. Keep every original passage accessible."""
import hashlib,re,json
from functools import lru_cache
import numpy as np
from app.ranking import CORPUS,read_case
from app.reading import analyze_lines,DELIVER,MUST,ASK,FORMAL,VERB
from app.vector import embed
NAMES=['context','task','optional','deliverable']
def digest(rows):
    return hashlib.sha256('\n'.join(r['text'] for r in rows).encode()).hexdigest()
@lru_cache(maxsize=1)
def annotation():
    gold={}
    for p in sorted(CORPUS.glob('roles_*.json')):
        part=json.loads(p.read_text('utf-8-sig'))
        if set(gold)&set(part):raise ValueError('多套标签含同一场赛题')
        gold.update(part)
    return gold
def labeled(key,rows):
    target=np.zeros(len(rows),dtype=np.int32)
    group=annotation()[key]
    for j,tag in enumerate(('task','optional','delivery'),1):
        for n in group.get(tag,[]):
            if not isinstance(n,int) or not 1<=n<=len(rows) or target[n-1]:
                raise ValueError(f'标注错误 {key} R{n}')
            target[n-1]=j
    return target
def flags(rows):
    feats=[];st=0;opt_dist=100;in_ex=False
    for i,r in enumerate(rows):
        s=r['text'].lower();k=r['kind']
        if re.search(r'^(?:requirements?|(?:your|the) task|problems to|your assignment|questions to|using the data|问题|建模要求|任务|请完成)',s):
            st=1
            opt_dist=100
        if re.search(r'(?:your (?:pdf )?solution (?:of|should)|one[- ]page summary sheet|ai use report|undergraduate contest in modeling|提交格式)',s):st=2
        if re.search(r'(?:may (?:wish|want) to consider|might (?:want|wish) to|optional (?:considerations|issues)|some (?:thoughts|examples)|examples include|以下仅供参考|例如|可选部分)',s):
            opt_dist=0
            in_ex=True
        if re.search(r'^(?:based on your analysis|share your insights|finally|your report|in addition|produce|deliver|provide a|submit|write|be sure to include|your team|using your|此外|要求|请提交|最后)',s):
            opt_dist=100;in_ex=False
        direct=bool(re.search(r'^(?:'+VERB+r')\b|^请|^如何|^(?:确定|计算|建立|设计|判断|验证|拟合|根据|结合|尝试|给出|利用|找出|使用|针对|预测|讨论|考虑|比较|分析|构造|量化|证明|说明|绘制|问题)',s))
        second=bool(re.search(r'\b(?:your(?:s)?|you|must|need to|asked to|we ask|you are to|our team)\b|你|请|需|务必|应当|须',s))
        feat=[len(s)<22,len(s)>170,len(s)>320,r['bullet'],r['hard'],k=='task',k=='optional',k=='deliverable',
              k in ('format','title'),k=='constraint',bool(DELIVER.search(s)),bool(FORMAL.search(s)),bool(MUST.search(s)),bool(ASK.search(s)),
              bool(re.search(r'[?？]',s)),bool(re.search(r'[:：]$',s)),direct,second,st==1,st==2,i/max(1,len(rows)),r['page']>1,
              bool(re.search(r'\b(?:may|could|optional|wish|examples?|might|perhaps|optional|you can choose|you can assume)\b|可选|可以',s)),
              bool(re.search(r'(?:page|页|write|editor|letter to|memo|致函|新闻稿|备忘录|信件|公开信|建议书|宣传材料)',s)),
              bool(re.search(r'(?:^as |^note|^the |^this |^there |^a |^according|^it |^in the|^在|^本题)',s)),
              bool(re.search(r'^(?:[0-9]|table|figure|version|fig |source|data description|表|图)',s)),
              bool(re.search(r'www\.|https?:|copyright|\.com|\.org|\.gov|\.csv|\.zip|\.xlsx|^.{0,10}©|@',s)),
              bool(re.search(r'^(?:which|what|how|should|where|who|when|can|is|has|do|would|if)\b',s)),opt_dist<=1,opt_dist<=6,in_ex]
        opt_dist+=1;feats.append(feat)
    x=np.array(feats,dtype='float32')
    if not len(rows):return x
    def left(x):return np.vstack((np.zeros_like(x[:1]),x[:-1]))
    def right(x):return np.vstack((x[1:],np.zeros_like(x[:1])))
    return np.hstack((x,.45*left(x),.45*right(x),.18*left(left(x)),.18*right(right(x))))
def features(rows,vectors):
    return np.hstack((flags(rows),vectors*5))
def softmax(x):
    y=np.exp(x-np.max(x,axis=-1,keepdims=True))
    return y/y.sum(-1,keepdims=True)
def decide(rows,pr):
    pred=np.argmax(pr,axis=1)
    for j,r in enumerate(rows):
        s=r['text']
        if r['kind'] in ('format','title'):pred[j]=0
        if r['kind']=='deliverable' and re.search(r'(?i)\b(?:memo(?:randum)?|letter to|page (?:letter|community letter|article)|handout|executive[- ]style summary)\b',s):pred[j]=3
        if re.search(r'[\u4e00-\u9fff]',s):
            if r['kind']=='deliverable':pred[j]=3
            elif r['kind']=='optional':pred[j]=2
            elif r['kind'] in ('task','constraint'):pred[j]=1
            elif not re.search('[?？]',s):pred[j]=0
    return pred
@lru_cache(maxsize=1)
def model():
    return dict(np.load(CORPUS/'segmenter.npz',allow_pickle=False))
def classify(text,key=None):
    rows=analyze_lines(text)
    if not rows:raise ValueError('没有读到可分析的句段，请提供完整题目。')
    if len(rows)>600:raise ValueError('题面包含超过 600 段。请单独提供题面，数据表可在实验页分析。')
    curated=False
    if key and key in annotation() and digest(rows)==digest(analyze_lines(read_case(key))):
        pred=labeled(key,rows)
        curated=True
    else:
        trained=model()
        x=features(rows,embed([r['text'] for r in rows]))
        pr=softmax(x@trained['coef'].T+trained['intercept'])
        pred=decide(rows,pr)
    for j,r in enumerate(rows):
        r['signal']=r['kind']
        r['kind']=NAMES[pred[j]] if pred[j] or r['signal'] not in ('title','format') else r['signal']
        r['curated']=curated
        if not curated:r['uncertain']=bool(pr[j].max()<.58 or pred[j]!=pr[j].argmax())
    return rows
