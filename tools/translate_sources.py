import sys,zipfile,json,time,os
from pathlib import Path
sys.path.insert(0,'tmp/mt/lib')
import ctranslate2 as ct
import sentencepiece as spm
D=Path('tmp/mt/translate-en_zh-1_9')
if not D.exists():
 with zipfile.ZipFile('tmp/mt/zh.zip') as z:
  for item in z.namelist():
   if item.startswith('translate-en_zh-1_9/model/') or item.endswith('sentencepiece.model'):z.extract(item,'tmp/mt')
sp=spm.SentencePieceProcessor(model_file=str(D/'sentencepiece.model'))
model=ct.Translator(str(D/'model'),device='cpu',compute_type='int8',inter_threads=1,intra_threads=8)
rows=json.load(open('tmp/source_rows.json',encoding='utf8'))['rows']
import re
import hashlib
def key(en):return hashlib.sha256(en.encode()).hexdigest()
def decode(tok):
    return ''.join(tok).replace('▁',' ').strip()
def run():
    out=Path('tmp/mt/translations.jsonl')
    done={json.loads(line)['key'] for line in out.read_text('utf8').splitlines()} if out.exists() else set()
    src={key(r['en']):r['en'] for r in rows}
    work=[(k,sp.encode(s,out_type=str)) for k,s in src.items() if k not in done]
    work.sort(key=lambda x:len(x[1]))
    start=time.monotonic()
    with out.open('a',encoding='utf8') as f:
        for at in range(0,len(work),72):
            seg=work[at:at+72]
            res=model.translate_batch([s for k,s in seg],beam_size=3,max_decoding_length=min(280,len(seg[-1][1])*3+36),length_penalty=1.,no_repeat_ngram_size=6,return_scores=True)
            for (k,s),z in zip(seg,res):
                print(json.dumps(dict(key=k,zh=decode(z.hypotheses[0]),score=round(z.scores[0],4)),ensure_ascii=False),file=f)
            f.flush()
            if at%288==0 or at+72>=len(work):
                print(at+len(seg),len(work),round(time.monotonic()-start,1),decode(res[-1].hypotheses[0])[:80],flush=True)
if __name__=='__main__':run()
