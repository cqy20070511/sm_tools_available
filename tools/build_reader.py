"""Ship only our teaching content, equations and local widgets, with no work history or original papers."""
import base64,json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from app.narrative import collections
from app.principles import principles
from app.ranking import cases
web=root/'app/web'
def src(path):return (web/path).read_text('utf8')
def selected(obj,keys):return {k:obj.get(k,'') for k in keys.split()}
def build():
    groups={m:title for title,ids in re.findall(r"    '([^']+)':'([a-z_0-9 ]+)'",src('study.js').split('const domains = {')[1].split('};')[0]) for m in ids.split()}
    lessons=collections('methods/lectures')
    guides=collections('corpus/guides')
    theory=principles()
    ms=[dict(selected(m,'id title sources keywords'),lecture=lessons[m['id']],theory=theory[m['id']],group=groups[m['id']])
        for f in ('catalog','extended') for m in json.loads((root/'methods'/f'{f}.json').read_text('utf8'))]
    qs=[dict(selected(c,'id name title contest year url official'),guide=guides[c['id']]) for c in cases()[::-1]]
    assert len(qs)==len(guides) and len(ms)==len(lessons)==len(theory)
    data=json.dumps(dict(methods=ms,cases=qs),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    css='\n'.join(src(x+'.css') for x in ['style','study','katex.min','live','lecture'])
    fonts={f.name:base64.b64encode(f.read_bytes()).decode('ascii') for f in web.glob('KaTeX_*.woff2')}
    css=re.sub(r'url\((KaTeX_[^)]*?\.woff2)\)',lambda m:'url(data:font/woff2;base64,'+fonts[m[1]]+')',css)
    assert css.count('data:font/woff2;')==20
    base=src('app.js')
    base=base[:base.index('function models()')]+base[base.index('function modal('):base.index('async function get(')]
    scripts=[src('katex.min.js'),base,src('live.js'),src('lecture.js'),src('story.js'),Path(__file__).with_name('reader.js').read_text('utf8')]
    scripts='\n'.join('<script>'+s.replace('</script',r'<\/script')+'</script>' for s in scripts)
    page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>美赛读题与算法讲义 · 离线读本</title>
<style>'''+css+'''
#bookhead{position:sticky;top:0;z-index:4;background:#fff;border-bottom:1px solid #dfe6f2;padding:13px 4vw}
#bookhead>div{max-width:1110px;margin:auto}#bookhead strong{font-size:16px;color:#15335d;margin-right:auto}
#bookhead .active{color:#174cb9;background:#edf4ff}#main{max-width:1190px}#shelf{margin-top:22px}
.shelflink h3{margin:9px 0;color:#132f5c}.shelflink p{color:#58718d}
footer{text-align:center;font-size:12px;color:#7587a0;padding:1rem 1rem 3rem}
@media(max-width:630px){#bookhead strong{display:none}#bookhead{padding:10px 18px}#main{padding:18px 12px}}
@media print{#bookhead,footer,#toast{display:none!important}}
</style><body><header id="bookhead"><div class="row"><strong>美赛读题与算法讲义</strong>
<a class="btn" href="#methods">算法讲义 · '''+str(len(ms))+'''</a><a class="btn" href="#read">真题导读 · '''+str(len(qs))+'''</a></div></header>
<main id="main"></main><dialog id="modal"><div class="modTop"><b id="modTitle"></b><button class="x" data-act="close">×</button></div><div id="modBody"></div></dialog><div id="toast" aria-live="polite"></div>
<footer>美赛工作台　/　离线读本　·　正文和互动示例无需联网，访问外部参考来源需要联网。</footer>
<!-- KaTeX
'''+src('KaTeX-LICENSE.txt')+''' -->
<script type="application/json" id="contents">'''+data+'</script>'+scripts+'</body></html>'
    dest=root/'guide/美赛读题与算法讲义.html'
    dest.parent.mkdir(exist_ok=True)
    temp=dest.with_suffix('.part')
    temp.write_text(page,encoding='utf8')
    temp.replace(dest)
    print(dest.name,len(ms),len(qs),dest.stat().st_size)
if __name__=='__main__':build()
