"""Isolated algorithm trial, selected only from the bundled function registry."""
import sys,json,math
from methods import run
def inspect(x):
    if isinstance(x,float) and not math.isfinite(x):raise ValueError('数值必须有限。')
    if isinstance(x,dict):
        for k,t in x.items():
            if isinstance(t,(int,float)) and abs(t)>500000 and k.lower() in ('n','n_samples','n_steps','samples','steps','n_iter','n_sims','repeat','n_runs','replicates','draws','iterations','n_boot','simulations','reps','trials','n_bootstrap','size','points'):
                raise ValueError('试算规模过大，请先减小抽样或迭代次数。')
            inspect(t)
    if isinstance(x,list):
        if len(x)>10000:raise ValueError('单个向量过长。')
        for a in x:inspect(a)
if __name__=='__main__':
    item=json.loads(sys.stdin.read())
    inspect(item)
    print(json.dumps(run(sys.argv[1],item),ensure_ascii=False,allow_nan=False))
