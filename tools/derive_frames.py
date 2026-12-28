"""Find replaceable noun phrases in the full corpus, keep literal interstitial text."""
from pathlib import Path
import re,json,collections
base=Path('tmp/mt')
KEEP=re.compile(r'(?:(?:a|an|the|our|this|these|that|such|both|all|each|their|its|other|two|different|following|other|previous|same|new|first|last|above|final|next|main|specific|proposed|corresponding|overall|given|possible|original|entire|optimal|initial|various|important|key|primary|major|significant|further|actual|predicted|estimated|observed|total|average|relative|maximum|minimum|largest|smallest|higher|lower|positive|negative|high|low|large|small|additional|available|historical|simulation|training|test|historical|important|basic|independent|dependent|random|input|output|best|worst|linear|mathematical|simple|alternative|valid|critical) )*(?:analys[ei]s|hypothes[ie]s|data|results?|percentages?|amounts?|effects?|impacts?|influences?|relationships?|associations?|correlations?|roles?|number|majority|range|proportion|part|level|degree|factors?|values?|parameters?|variables?|indicators?|coefficients?|samples?|observations?|weights?|probabilit(?:y|ies)|distributions?|model(?:s|ing)?|algorithms?|predictions?|estimates?|outputs?|inputs?|solutions?|assumptions?|objectives?|conditions?|constraints?|approach(?:es)?|methods?|differences?|errors?|accuracy|comparisons?|conclusions?|limitations?|advantages?|trends?|periods?|cases?|scenarios?|situations?|process(?:es)?|examples?|tasks?|questions?|problems?|steps?|sections?|parts?|papers?|stud(?:y|ies)|research|work|points?|ways?|figures?|tables?|equations?|functions?|mean|sum|median|ratio|average|variance|change|increase|decrease|time|costs?|extent|reason|order|basis|addition|consequence|fact|hand|contrast|instance|terms|purpose|aim|goal|respect|significance|importance|sensitivity|stability|performance|test|practice|detail|information)',re.I)
def mask(s,parses):
    ts,ns=parses
    if len(ts)>55 or not s.endswith('.') or not s[:1].isupper() or not ns:return
    if not any(t[5]=='ROOT' and t[3] in ('VERB','AUX') for t in ts):return
    if not any(t[5] in ('nsubj','nsubjpass','expl') for t in ts):return
    if re.search(r'[\[\]{}=\\|_<>+@/:;~]| [.,]|^And |^But |^Where |^Because of this,|[a-z]\.[a-z]',s):return
    parts=[];names=[];start=0
    for a,b,i in ns:
        if ts[i][3] not in ('NOUN','PROPN'):continue
        begin=ts[a][1];end=ts[b-1][1]+len(ts[b-1][0])
        val=s[begin:end]
        if KEEP.fullmatch(val) or val.lower() in ('other words','one hand','the other hand','the same time','each other','real life','the same way','the following','the rest','the latter','the former','the end','a result','general','turn','particular','our opinion','conclusion','summary','the future'):continue
        if val.startswith(("'","’")) or re.search(r'[,()]|[’\']s\b',val):return
        if val not in names:names.append(val)
        if len(names)>5:return
        parts.extend((s[start:begin],'XYZMN'[names.index(val)]))
        start=end
    if not names:return
    res=''.join(parts)+s[start:]
    if re.search(r"[^A-Za-z ,.\-']| [A-Z][A-Za-z]+|[a-zA-Z][XYZMN]\b|\b[XYZMN][a-zA-Z]|(?:[\w]|\b)(?:references?|fig|equation|table|figure|appendix)\b|\. .|^(?:Thus|So),? [a-z]t | (?:as follows|the following)\.",res):return
    if len(res.split())<5 or len(res.split())>31 or len(re.findall('[a-z]{3,}',res))<2:return
    if set(re.findall(r'\b[XYZMN]\b',res))!=set('XYZMN'[:len(names)]):return
    if not re.search(r'\b(?:we|is|are|can|cannot|would|will|could|may|might|should|must|was|were|have|has|had|our|results|model|shows?|indicates?|suggests?|based|since|when|if|because|leads?|affects?|depends?|increase[ds]?|decrease[ds]?|according|provides?|remains?|becomes?|plays?|represents?|follows?|means?|requires?|allows?|helps?|reflects?|corresponds?|assume|uses?|tends?)\b',res,re.I):return
    return [res,names]
def run():
    rows=json.loads(Path('tmp/source_rows.json').read_text('utf-8'))['rows']
    with (base/'parses.jsonl').open(encoding='utf8') as f:
        frames=[mask(r['en'],json.loads(p)) for r,p in zip(rows,f,strict=True)]
    (base/'mask.json').write_text(json.dumps(frames,ensure_ascii=False),'utf8')
    from translate_sources import sp,model,decode
    inputs=sorted(set(x[0] for x in frames if x),key=len)
    print('frame count',len(inputs),flush=True)
    dest=base/'frames_zh.json'
    cache=json.loads(dest.read_text('utf8')) if dest.exists() else {}
    inputs=[s for s in inputs if s not in cache]
    for k in range(0,len(inputs),96):
        batch=inputs[k:k+96]
        out=model.translate_batch([sp.encode(s,out_type=str) for s in batch],beam_size=3,num_hypotheses=2,max_decoding_length=140,no_repeat_ngram_size=6)
        for s,res in zip(batch,out):
            cache[s]=[decode(h) for h in res.hypotheses]
        if k%480==0:print(k,flush=True);dest.write_text(json.dumps(cache,ensure_ascii=False),'utf8')
    dest.write_text(json.dumps(cache,ensure_ascii=False),'utf8')
if __name__=='__main__':run()
