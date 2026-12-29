"""Check dependencies and show parallel batches. Python 3.9+, standard library."""
import csv,sys
from graphlib import TopologicalSorter,CycleError

def order(rows):
    deps={}
    for n,r in enumerate(rows,2):
        key=r['id'].strip()
        if not key or key in deps or not r['required_output'].strip():
            raise ValueError(f'第 {n} 行 id 重复、空白或缺交付物')
        deps[key]={s.strip() for s in r['depends'].split(',') if s.strip()}
    if not deps:
        raise ValueError('请先填写任务表')
    unknown=set().union(*deps.values())-deps.keys()
    if unknown:
        raise ValueError('未知上游 '+str(sorted(unknown)))
    t=TopologicalSorter(deps)
    t.prepare()
    while t.is_active():
        items=sorted(t.get_ready())
        yield items
        t.done(*items)

if __name__=='__main__':
    try:
        with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
            for i,batch in enumerate(order(csv.DictReader(f)),1):
                print(i,*batch)
    except (ValueError,KeyError,IndexError,AttributeError,CycleError) as e:
        sys.exit(f'检查 tasks.csv 的列、编号和依赖关系：{e}')
