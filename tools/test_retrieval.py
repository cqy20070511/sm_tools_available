"""Frozen-model test on independently written problems, without example lookup."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.ranking import *
def report():
    r=recommender();tests=load('methods/benchmarks.json');rows=[]
    for t in tests:
        out=r.analyze(t['text'])
        meth=[m['id'] for m in out['methods'][:5]]
        top=sorted(set(t['methods'])&set(meth))
        rows.append(dict(id=t['id'],language='zh' if re.search(r'[\u4e00-\u9fff]',t['text']) else 'en',target=t['methods'],predicted=meth,hits=top))
    metrics={}
    for lang in ['zh','en','all']:
        sub=[t for t in rows if lang=='all' or t['language']==lang]
        n=len(sub)
        metrics[lang]=dict(n=n,hit=sum(bool(t['hits']) for t in sub),all_hit=sum(len(t['hits'])==len(t['target']) for t in sub),
                           recall=round(sum(len(t['hits'])/len(t['target']) for t in sub)/n,4),precision=round(sum(len(t['hits'])/5 for t in sub)/n,4))
    (CORPUS/'benchmark.json').write_text(json.dumps(dict(metrics=metrics,detail=rows),ensure_ascii=False,indent=2),encoding='utf8')
    print(metrics)
    print([i['id'] for i in rows if not i['hits']])
if __name__=='__main__':report()
