"""Extract text and keep source coordinates. Run collect_problems.py first."""
import re, json, hashlib, unicodedata, zipfile, os
from pathlib import Path
from bs4 import BeautifulSoup
import pymupdf as fitz
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[1]
HOME=ROOT/'corpus'
RAW=HOME/'raw'
TEXT=HOME/'text'
TEXT.mkdir(exist_ok=True)
def load(p):
    return json.loads((HOME/p).read_text(encoding='utf-8-sig'))
def get_html(file):
    s=BeautifulSoup((RAW/file).read_bytes(),'lxml')
    return ' '.join(s.get_text(' ',strip=True).split())
def pdf(src):
    with fitz.open(stream=src,filetype='pdf') as doc:
        entries=[]
        for p in doc:
            t=p.get_text()
            if len(t.strip())<90 and len(p.get_drawings())>100:
                tp=p.get_textpage_ocr(tessdata=os.path.relpath(ROOT/'app/tessdata'),language='eng',dpi=210,full=True)
                t=p.get_text(textpage=tp)
            entries.append(t)
        return '\n\f\n'.join(entries)
def old(y,c):
    if y<1995:return f'{y}{c}.pdf',None
    if c=='C':
        if y in (1999,2000,2002,2005):
            f={1999:'1999icmProblem.htm',2005:'2005.html'}.get(y,f'{y}_icm.php')
            t=get_html(f)
            if y in (2000,2002):t=t[322:].lstrip()
            if y==2005:t=t[t.index('2005 ICM Problem'):]
            return f,t
        if y in (2006,2012):
            f,sub={2006:('2006_2006 ICM.zip','2006 ICM/2006ICM.pdf'),2012:('2012_2012_ICM.zip','2012_ICM/2012_ICM_Problem.pdf')}[y]
            with zipfile.ZipFile(RAW/f) as z:return f,pdf(z.read(sub))
        return next(p.name for p in RAW.glob(str(y)+'_*.pdf')),None
    f=f'{y}mcmProblems.htm' if y<=1999 else f'{y}_mcm.php' if y<=2002 else f'{y}.html'
    t=get_html(f)
    a=list(re.finditer(r'problem\s+A\b',t,re.I))[-1].start()
    b=next(re.finditer(r'problem\s+B\b',t[a:],re.I)).start()+a
    k=re.search(r'\b(?:\d{4} )?ICM Problem',t[b:],re.I)
    return f,(t[a:b] if c=='A' else t[b:b+k.start() if k else None])
def titles():
    for ys,fields in load('raw/matrix.json').items():
        if int(ys)>2026:continue
        for part,t in enumerate(fields):
            v=t['text']
            if v.startswith('_'):continue
            labels=re.split(r'Problem\s+([A-FYZ])\s*:\s*',v)
            pairs=zip(labels[1::2],labels[2::2]) if len(labels)>1 else [('C',v)]
            for c,title in pairs:
                yield int(ys),c,title.strip(),('ICM' if part else 'MCM'),next((u for s,u in t['links'] if 'Problem '+c in s),t['links'][0][1] if t['links'] else '')
def attached(y,c,names):
    if y==2006 and c=='C' or y==2012 and c=='C':return [f for f in names if f.startswith(str(y)) and f.endswith('.zip')]
    if y<2016:return []
    def match(f):
        if not f.startswith(str(y)+'_'):return False
        if f.endswith('.pdf') and 'Addendum' not in f:return False
        if not re.search(r'\.(zip|csv|xlsx|tsv|pdf)$',f,re.I):return False
        if 'Boats' in f:return c=='Y'
        if any(k in f for k in ('fullevents','matches.csv','passingevents')) and y==2020:return c=='D'
        if 'Problem_D' in f:return c=='D'
        return c=='C'
    return sorted(f for f in names if match(f))
def main():
    files={i['file']:i for i in load('downloads.json') if 'size' in i}
    data=[]
    for y,c,title,contest,portal in titles():
        key=str(y)+c
        p=TEXT/f'{key}.txt'
        file,body=old(y,c) if y<2015 or y==2015 and c in 'AB' else (f'{y}_{y}_{contest}_Problem_{c}.pdf',None)
        meta=files.get(file,{})
        if meta and body is None:body=pdf((RAW/file).read_bytes())
        if body:
            body=unicodedata.normalize('NFKC',body).replace('\x00','').replace('\xad','').strip()
            p.write_text(body,encoding='utf-8',newline='\n')
        else:print('no text',key)
        items=attached(y,c,files)
        data.append(dict(id=key,year=y,problem=c,contest=contest,title=title,url=meta.get('source',portal),
            source='社区归档' if 'githubusercontent' in meta.get('source','') else ('COMAP 官网' if meta else '题名索引'),
            official=portal,file=file if meta else '',chars=len(body or ''),pages=body.count('\f')+1 if body else 0,
            ocr=(key=='2020A'),
            hash=hashlib.sha256(body.encode('utf8')).hexdigest() if body else '',attachments=items))
    (HOME/'problems.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print('Titles',len(data),'texts',sum(bool(i['chars']) for i in data),'with data',sum(bool(i['attachments']) for i in data))
    print('short texts',[(i['id'],i['chars']) for i in data if i['chars']<500])
if __name__=='__main__':main()
