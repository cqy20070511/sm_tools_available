"""Train an offline recommender on labeled problem statements and save a temporal evaluation."""
import os,sys,itertools,time,hashlib
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.ranking import *
def metrics(y,s,k):
    ix=np.argsort(-s,axis=1,kind='stable')[:,:k]
    hit=np.take_along_axis(y,ix,axis=1).sum(1)
    true=y.sum(1)
    return {n:round(float(val),4) for n,val in dict(hit_rate=(hit>0).mean(),recall=(hit/true).mean(),precision=(hit/k).mean(),all_covered=(hit==true).mean()).items()}
def run():
    ps=cases();methods=load('methods/catalog.json');mids=[m['id'] for m in methods]
    assert len(set(i['id'] for i in ps))==len(ps)
    for p in ps:
        assert set(p['tags'])<=set(TAGS) and set(p['methods'])<=set(mids),p['id']
    texts=[training_text(read_case(p['id'])) for p in ps]
    assert len(set(texts))==len(ps) and min(map(len,texts))>50
    vstore=dict(np.load(CORPUS/'vectors.npz',allow_pickle=False))
    yy=np.array([p['year'] for p in ps])
    X=words(texts);v=np.stack([vstore[p['id']] for p in ps]);c=cue_vector(texts)
    mv=np.stack([vstore['method_'+m] for m in mids])
    y=np.hstack([hot(ps,'tags',TAGS),hot(ps,'methods',mids)])
    tsize=len(TAGS)
    # Split by date. Tune only with years before 2024.
    def compare(train,ix,lam,mix,weight):
        mdl=fit(X[train],v[train],c[train],y[train],lam,mix)
        q=score(mdl,X[ix],v[ix],c[ix],X[train])[0]
        ts,ms=blend(q,[texts[i] for i in np.flatnonzero(ix)],v[ix],mv,methods,weight)
        base=np.tile(y[train].mean(0),(ix.sum(),1))
        def subset(aa,bb):
            return dict(task_top3=metrics(y[ix,:tsize],aa,3),method_top5=metrics(y[ix,tsize:],bb,5))
        return subset(ts,ms),subset(base[:,:tsize],base[:,tsize:]),ts,ms
    grid=[]
    for lam,mix,weight in itertools.product((.18,.65,1.8),(.35,.75,1.0),(.13,.24,.4)):
        stats,_,_,_=compare(yy<=2020,(yy>=2021)&(yy<=2023),lam,mix,weight)
        score_val=(stats['task_top3']['recall']+stats['method_top5']['recall'])/2
        grid.append((score_val,lam,mix,weight,stats))
    best=max(grid,key=lambda t:t[0])
    _,lam,mix,weight,dev=best
    test=yy>=2024
    stats,base,ts,ms=compare(~test,test,lam,mix,weight)
    details=[]
    for j,i in enumerate(np.flatnonzero(test)):
        p=ps[i]
        predicted=[mids[f] for f in order(ms[j])[:5]]
        tasks=[TAGS[f] for f in order(ts[j])[:3]]
        details.append(dict(id=p['id'],label_tasks=p['tags'],tasks=tasks,label_methods=p['methods'],methods=predicted,
            missed=[m for m in p['methods'] if m not in predicted]))
    result={'train_size':int((yy<=2020).sum()),'dev_size':int(((yy>=2021)&(yy<=2023)).sum()),'test_size':int(test.sum()),
            'final_size':len(ps),'labels':{'tasks':TAGS,'methods':mids},'hyperparams':dict(lam=lam,mix=mix,weight=weight),
            'dev':dev,'holdout':stats,'frequency_baseline':base,'per_problem':details,'grid':grid,
            'lesson_hash':hashlib.sha256((CORPUS/'lessons.txt').read_bytes()).hexdigest(),
            'text_hash':hashlib.sha256('\n'.join(texts).encode()).hexdigest()}
    (CORPUS/'evaluation.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
    model=fit(X,v,c,y,lam,mix)
    np.savez_compressed(CORPUS/'ranker.npz',**model,weight=weight,full_vectors=v,method_vectors=mv,
       keys=[p['id'] for p in ps],method_ids=mids)
    sparse.save_npz(CORPUS/'terms.npz',X)
    print('training / dev / holdout',result['train_size'],result['dev_size'],result['test_size'])
    print('HP',result['hyperparams'],'test',stats,'baseline',base)
    print('no method hit', [p['id'] for p in details if len(p['missed'])==len(p['label_methods'])])
if __name__=='__main__':run()
