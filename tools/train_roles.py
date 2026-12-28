"""Fit a multilingual linear classifier for sentence roles without mixing years."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.roles import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report,confusion_matrix
def run():
    anns=annotation()
    vecs=dict(np.load(CORPUS/'lines.npz',allow_pickle=False))
    assert len(anns)==68, f'Expected all 68, got {len(anns)}'
    allrows=[];xs=[];ys=[];keys=[];base=[]
    for key in sorted(anns):
        rows=analyze_lines(read_case(key))
        assert vecs[key+'_sha'].item()==digest(rows),key
        x=features(rows,vecs[key]);y=labeled(key,rows)
        for r in rows:base.append({'task':1,'constraint':1,'optional':2,'deliverable':3}.get(r['kind'],0))
        allrows.extend(rows);xs.append(x);ys.extend(y.tolist());keys.extend([key]*len(rows))
    x=np.vstack(xs);y=np.array(ys)
    idx=np.array([int(k[:4])<2024 for k in keys])
    def train(s):return LogisticRegression(class_weight={0:1.,1:1.35,2:2.6,3:2.},max_iter=750).fit(x[s],y[s])
    m=train(idx)
    proba=m.predict_proba(x[~idx])
    testrows=[r for r,v in zip(allrows,idx) if not v]
    pred=decide(testrows,proba)
    def report(labels):
        return classification_report(y[~idx],labels,target_names=NAMES,output_dict=True,zero_division=0)
    result=dict(train=int(idx.sum()),test=int((~idx).sum()),source='2016–2023 → 2024–2026',confusion=confusion_matrix(y[~idx],pred).tolist(),
                scores=report(pred),rule_reference=report(np.array(base)[~idx]),
                errors=[dict(id=k,row=r['id'],label=NAMES[gold],prediction=NAMES[q]) for k,r,gold,q in zip(np.array(keys)[~idx],testrows,y[~idx],pred) if gold!=q])
    m=train(np.ones(len(y),dtype=bool))
    np.savez_compressed(CORPUS/'segmenter.npz',coef=m.coef_,intercept=m.intercept_,labels=NAMES)
    (CORPUS/'roles_evaluation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(result['train'],result['test'],result['scores'])
if __name__=='__main__':run()
