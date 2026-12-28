"""Batch syntax analysis of local paper prose for reusable pattern mining."""
import sys,json,re,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'tmp/mt'
sys.path.insert(0,str(BASE/'nlp'))
def parse():
    import en_core_web_sm
    nlp=en_core_web_sm.load(disable=['ner'])
    rows=json.loads((ROOT/'tmp/source_rows.json').read_text('utf8'))['rows']
    start=time.monotonic()
    with (BASE/'parses.jsonl').open('w',encoding='utf8') as out:
        for i,doc in enumerate(nlp.pipe((x['en'] for x in rows),batch_size=100)):
            vals=[[t.text,t.idx,t.lemma_,t.pos_,t.tag_,t.dep_,t.head.i,t.left_edge.i,t.right_edge.i+1] for t in doc]
            np=[[c.start,c.end,c.root.i] for c in doc.noun_chunks]
            print(json.dumps([vals,np],ensure_ascii=False),file=out)
            if i%600==0:print(i,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':parse()
