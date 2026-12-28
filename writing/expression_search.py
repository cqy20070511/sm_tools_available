"""Local bilingual retrieval, expression alignment and conservative slot filling."""
from functools import lru_cache
from pathlib import Path
import hashlib,json,re,unicodedata
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

HERE=Path(__file__).resolve().parent
BOOK=HERE/'phrasebook.json'
FILES=(BOOK if BOOK.exists() else HERE/'phrasebook.public.json', HERE/'phrase_model.npz', HERE/'phrase_terms.txt')
SLOT=re.compile(r'\[([^\[\]]+)\]')
def clean(s):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).lower().strip('。.,;?!，；')
def flat(s):
    return re.sub(r'[^a-z0-9\u4e00-\u9fff]+','',clean(s))

def units(text):
    chunks=[t.strip(' \r\t,，') for t in re.split(r'[。；;！？!?\n]+|(?<=[a-zA-Z])\.\s+(?=[A-Z])',text.strip()) if t.strip(' \r\t,，')]
    if len(chunks)>20 or len(text)>3200 or any(len(t)>500 for t in chunks):
        raise ValueError('请每次输入最多 20 句、共 3200 字，单句最多 500 字。')
    return chunks

def percent(m):
    digits='零一二三四五六七八九'
    s=m[1]
    if s[0].isdigit():return s+'%'
    whole,_,dec=s.partition('点')
    if whole=='一百':n=100
    elif len(whole)==1 and whole in digits:n=digits.index(whole)
    elif re.fullmatch('[一二三四五六七八九]?十[一二三四五六七八九]?',whole):
        a,_,b=whole.partition('十')
        n=(digits.index(a) if a else 1)*10+(digits.index(b) if b else 0)
    else:return m[0]
    return str(n)+('.'+''.join(str(digits.index(x)) for x in dec) if dec else '')+'%'

def normalize_zh(s):
    s=unicodedata.normalize('NFKC',s).strip(' 。.，,;；!！')
    s=re.sub(r'百分之(\d+(?:\.\d+)?|[零一二三四五六七八九十百]+(?:点[零一二三四五六七八九]+)?)',percent,s)
    s=re.sub(r'(\d)\s+%',r'\1%',s)
    s=re.sub(r'\s*([,、])\s*',',',s)
    s=re.sub(r'^(本研究|本文|本团队|本小组|我们团队|本队)(?!的)','我们',s)
    s=re.sub('我们(?:可以|首先|先|进一步|还|拟|选择|决定)','我们',s)
    s=re.sub('(?:运用|借助|选用|采用|使用|利用|应用|通过|用)(?:了)?','用',s)
    s=s.replace('对比于','相比').replace('相较于','相比').replace('相对于','相比')
    s=re.sub(r'^相比(?:于)?(.+?)(?:相比)?[,，]',r'与\1相比,',s)
    s=re.sub(r'^和(.+?)相比',r'与\1相比',s)
    s=re.sub(r'(?:变少了|(?<!减)少了|(?<!降)低了)(?=\s*\d+(?:\.\d+)?(?:个?百分点|%))','减少了',s)
    s=re.sub(r'(?:多了|(?<!提)高了|(?<!上)涨了)(?=\s*\d+(?:\.\d+)?(?:个?百分点|%))','增加了',s)
    s=re.sub(r'(?:下降|降低|减少|下跌|减小|降(?=[至到了为\d]))(到了|到|至|了|为)?',lambda m:'降低'+('到' if m[1] in ('到','到了','至','为') else '了'),s)
    s=re.sub(r'(?:上升|上涨|提高|提升|增加|增长|[升增](?=[至到了为\d]))(到了|到|至|了|为)?',lambda m:'提高'+('到' if m[1] in ('到了','到','至','为') else '了'),s)
    s=re.sub('和(?=.{1,18}呈[正负]相关)','与',s)
    s=re.sub(r'(?:对模型进行|进行|用)([一二三四五六七八九十0-9]+)折交叉验证(?:评估模型|评价模型|来评估模型|验证模型|对模型进行验证)?(?:性能)?$',r'用\1折交叉验证评估模型性能',s)
    s=re.sub(r'^(?:我们)?(?:用|取)?(?:过去|前)([一二三四五六七八九十0-9]+)天(?:的)?(?:数据)?(?:求|算|计算)?平均(?:值|数)?,?(?:不包含|不含|不包括|排除)(?:今天|当天)$',r'我们计算此前\1天的平均值,不计入当天',s)
    s=re.sub(r'^(?:我们)?(?:希望|想要|想)?使(.+?)尽可能(低|高)$',lambda x:'我们的目标是'+('最小化' if x[2]=='低' else '最大化')+x[1],s)
    s=re.sub('了到','到',s)
    s=s.replace('到了','到').replace('来预测','预测').replace('来估计','估计').replace('来验证','验证').replace('来求解','求解')
    s=re.sub(r'(通过|用)(.+?)对(.+?)进行预测$',r'用\2预测\3',s)
    s=s.replace('进行预测','预测').replace('构建','建立').replace('使用','用').replace('假定','假设')
    return s.strip()
def grammar(zh):
    # Literal material must match. A filled value can only come from the user's own text.
    fragments=SLOT.split(zh.strip(' 。.，,;；!！'))
    parts=[]
    slots=[]
    for i,f in enumerate(fragments):
        if i%2:
            parts.append('([^,。;!?]{1,64}?)');slots.append(f)
        else:
            parts.append(re.escape(normalize_zh('∎'+f+'∎')[1:-1]).replace(',','[,]?'))
    expr=''.join(parts).replace('我们','(?:我们)?')
    return re.compile('^'+expr+'$',re.I),slots
def glossary():
    pairs={}
    for line in FILES[2].read_text('utf8').splitlines():
        if not line.strip():continue
        names,english=line.split('|')
        for k in names.split():pairs[clean(k)]=english
    return pairs
def term(value,terms):
    s=value.strip().strip('“”"')
    if clean(s) in terms:return terms[clean(s)]
    if re.fullmatch(r"[\w .,≤≥/+%±°^()=₀-₉α-ω-]+",s,re.ASCII) and re.search(r'[a-zA-Z0-9α-ω]',s):return s
    m=re.fullmatch(r'([-+−]?\d+(?:\.\d+)?)(个百分点|小时|天|分钟|千米|公里|米|千克|吨|美元|元|%|％|倍)',s)
    if m:
        munit={'个百分点':'percentage points','小时':'hours','天':'days','分钟':'minutes','千米':'km','公里':'km','米':'m','千克':'kg','吨':'tonnes','美元':'USD','元':'CNY','倍':'times','%':'%','％':'%'}[m[2]]
        if munit=='%':return m[1]+'%'
        if munit in ('USD','CNY'):return munit+' '+m[1]
        if abs(float(m[1]))==1:munit=munit.removesuffix('s')
        return m[1]+' '+munit
    if re.fullmatch(r'[$]?[A-Za-zα-ωΑ-Ω](?:_[a-z0-9]+)?[$]?',s):return s
    return ''
def change(s):
    if re.search('前后|下降前|上涨前|降温|降雨|降水|降噪|降维|升维|升温|增长率|增长速度|上升趋势|下降趋势',s):return ''
    s=normalize_zh(s)
    if '先' in s and '后' in s and '提高' in s and '降低' in s:return '转折'
    return next((m for m in ('提高到','提高了','降低到','降低了','正相关','负相关','最小化','最大化') if m in s),'')
def extract(p,grammar_,s,lex):
    exp,slots=grammar_
    if not slots:return {},False
    m=exp.fullmatch(s)
    if not m:return {},False
    fields={}
    for k,raw in zip(slots,m.groups()):
        raw=raw.strip()
        if raw in ['我们','结果','主要','模型结果','本文'] and raw not in lex:return {},False
        if k=='指标' and re.search('从|相比|基于|我们|对比|图示',raw):return {},False
        if k in ('符号','记号') and not re.fullmatch(r'[\wα-ωΑ-Ω_]{1,16}',raw,re.ASCII):return {},False
        if k in ('基期','时期','时段','时点','观测时点','截止时刻','未来时点','训练期','测试期') and not re.search(r'\d|期|年|季|月|日|周|时|过去|当下|目前|开始|结束|baseline period|year|month',raw,re.I):return {},False
        if k in ('图号','表号','方程号') and not re.fullmatch(r'(?:[A-Za-z]\.?[0-9]+|\d+)(?:\.\d+)*[a-zA-Z]?|[IVX]+',raw):return {},False
        if k in ('折数','点数','天数','窗口长度') and not re.fullmatch(r'(?:\d+(?:\.\d+)?|[一二三四五六七八九十百]+|[Kk])',raw):return {},False
        if k in ('幅度','初值','终值','点数') and re.search('个百分点',raw) and not re.fullmatch(r'[-+]?\d+(\.\d+)?个百分点',raw):return {},False
        if k=='基准' and re.fullmatch(r'\d{4}(?:年)?',raw):return {},False
        val=term(raw,lex)
        if k=='基期' and re.fullmatch(r'\d{4}年',raw):val=raw[:4]
        if k in ('终值','初值','幅度','图号','表号','数值','点数') and not re.search(r'[0-9]',raw) and not val:return {},False
        if k in fields and fields[k]['zh']!=raw:return {},False
        if p['en'].startswith('['+k+']') and val and len(val)>1 and k not in ('符号','记号'):val=val[:1].upper()+val[1:]
        fields[k]={'zh':raw,'en':val}
    return fields,True
def tokenise(s):
    tokens=re.findall('[a-z]+[0-9]*|[0-9]+|[\u4e00-\u9fff]+',s.lower())
    for t in tokens:
        if t.isascii():yield t
        else:
            for n in (1,2,3):
                for i in range(len(t)-n+1):yield t[i:i+n]
def labels(s):return [part for part in re.split(r'[\s,，、]+',s) if len(part)>1]
def spoken(s):
    value=re.sub(r'^(?:我(?:们)?(?:想要|想|要|是想)(?:写|表达|说|说明|表示|描述)(?:一下|的是|的意思是|的是说)?|帮我(?:写|翻译)(?:一下)?|就是说|说白了|大概意思是|意思是|怎么(?:用英文|用英语)?(?:写|表达|说)(?:一下)?|用英语怎么说)[，,：:\s]*','',s.strip())
    value=re.sub(r'[,，\s]*(?:这个|这句|这句话|这用|用)?(?:英语|英文|论文里)?(?:怎么(?:写|表达|说|翻译|讲)(?:才地道|比较好|好点|啊|呢)?|该怎么说)$','',value)
    return value or s

def conflict(zh,signals,flag,other,text):
    # A changed ranking, a changed winner and a small numerical shift are
    # different conclusions. Keep contrary claims out of the rewrite options.
    fixed=any(x in signals for x in ('调整参数没有改变排序','每次检验中排名第一的都是同一个方案'))
    moved=any(x in signals for x in ('排序发生了变化','改变权重后，排名第一的方案发生了变化'))
    if fixed and re.search('排名第一的方案发生了变化|排序发生了变化|排序.*发生反转',zh):return True
    if moved and re.search('排序保持不变|没有改变排序|同一个方案|每个情景中都排名第一',zh):return True
    if '每次检验中排名第一的都是同一个方案' in signals and '排序' in zh and not re.search('顺序|排序|排名都',text):return True
    if '两者通常同向变化' in signals and '负相关' in zh:return True
    if flag and other and flag!=other and {flag,other} in ({'正相关','负相关'},{'最小化','最大化'}):return True
    if flag[:2] in ('降低','提高') and other[:2] in ('降低','提高') and flag!=other:
        if '从' not in text and not ('先' in text and '后' in text):return True
    return False

@lru_cache(maxsize=384)
def encoded(s):
    from app.vector import embed
    return embed([s],'query')[0]

class Index:
    def __init__(self):
        txt=FILES[0].read_text('utf8')
        self.version=hashlib.sha256(txt.encode()).hexdigest()[:13]
        self.data=json.loads(txt)
        self.data['version']=self.version
        self.items=self.data['pairs']
        self.lex=glossary()
        self.data['terms']=self.lex
        self.g=[grammar(p['zh']) if p['kind']=='frame' else None for p in self.items]
        self.flags=[change(p['zh']) if p['kind']=='frame' else '' for p in self.items]
        self.n=sum(p['kind']=='frame' for p in self.items)
        self.stop=self.n+self.data['count']
        from writing.usage import Usage
        embedding_version=self.data.pop('embeddingVersion',self.version)
        self.usage=Usage(self.items[self.n:self.stop],HERE/'usage_model.npz',embedding_version,tokenise,self.data.pop('usageIndices',None))
        self.data['usageCount']=len(self.usage.entries)
        self.normal=list(range(self.n))+list(range(self.stop,len(self.items)))
        self.orals=[[flat(q) for q in p['queries']] for p in self.items[:self.n]]
        self.tags=[labels(p['tags']) for p in self.items]
        self.look=[(flat(p['zh']),flat(p['en'])) for p in self.items]
        self.vec=TfidfVectorizer(analyzer=tokenise,sublinear_tf=True,dtype=np.float32)
        self.bank=self.vec.fit_transform([' '.join([p['zh'],p['tags'],p['en'],*p.get('queries',[]),
             *(v['en'] for v in p.get('variants',[])),*(b[1] for b in p.get('bits',[])),
             p.get('frame',{}).get('zh',''),p.get('frame',{}).get('en','')]) for p in self.items])
        self.model=None
        if FILES[1].is_file():
            with np.load(FILES[1],allow_pickle=False) as model:
                if str(model['version'])==embedding_version and len(model['x'])==len(self.items):self.model=dict(model)
    def rank(self,text):
        original=text
        text=spoken(text)
        lexical=(self.bank@self.vec.transform([text]).T).toarray().ravel()
        mode='关键词'
        score=.78*lexical
        oral=None
        q=None
        m=self.model
        if m is not None:
            try:
                from app.vector import norm
                q=encoded(text)
                z=norm(q-m['cx'])
                zh=m['x']@z
                pred=m['y']@norm(z@m['w'])
                # Direct query/passage scores are centered against this query's other candidates.
                cross=m['en']@q
                cross=cross-np.median(cross)
                score=.47*lexical+.35*zh+.23*pred+.95*cross
                oral=(m['oral']@norm(q-m['co'])).reshape(self.n,3)
                score[:self.n]+=.49*oral.max(axis=1)
                mode='中英语义与关键词'
            except (OSError,RuntimeError,ImportError,ValueError):pass
        s=normalize_zh(text);t=flat(text);flag=change(text)
        special=[]
        for query,label in [
         (r'(?=.*(?:没填|没写|缺测|空白|空着|漏记|缺失|没记录))(?=.*(?:零|0))','空白项'),
         (r'(?=.*(?:缺几天|断了|断档|断开|缺口|空缺|断点|缺失|空着|没记|缺了|漏了))(?=.*(?:连线|连条线|前后|两端|两边|两头|直线|插值))','线性插值'),
         (r'(?=.*(?:去掉|删掉|去除|拿掉|移除|不用))(?=.*(?:一部分|模块|组件|特征))','消融实验'),
         (r'(?=.*(?:过去|前|连续|滚动|最近))(?=.*(?:平均|均值))','移动平均'),
         (r'先(?:增|升|上升|涨).*?(?:后|再)(?:下降|跌|降|减)','先升后降'),
         (r'先(?:减|降|下降|跌).*?(?:后|再)(?:上升|涨|升|增)','先降后升'),
         (r'^然而$|转折词|转折句|转折关系|^但是$|表示.*转折','然而'),
         (r'(?=.*(?:排名|顺序|名次|排序|排出来|先后|排的))(?=.*(?:没变|不变|不动|没动|照旧|(?<!不)一样|不受影响|没换|没啥变化|没改变))','调整参数没有改变排序'),
         (r'(?=.*(?:第一|首选|最佳|第一名|最优|最好的|最前))(?=.*权重)(?=.*(?:就换|也换|跟着换|变了|就变|会变|不一样|反过来|换了个|跟着变|也变))(?!.+(?:没变|没换|不变))','改变权重后，排名第一的方案发生了变化'),
         (r'(?=.*(?:第一|首选|最佳))(?=.*(?:不变|一直|没动|不动|没变|没换|一样的|还是))','每次检验中排名第一的都是同一个方案'),
         (r'(?=.*(?:权重|参数))(?=.*(?:排序|排名|顺序|名次|排出来))(?=.*(?:不一样|反过来|跟着变|变了|翻转|颠倒|反转|也变|会变))','排序发生了变化'),
         (r'(?=.*(?:参数|权重|系数))(?=.*(?:小|不大|没啥|没怎么|差不多|没什么|没变|不太变|没多大|几乎没|没动))(?!.+(?:名次|排|顺序|别的|其他|其余))','参数变化对结果影响很小'),
         (r'(?=.*(?:其他|其它|其余|剩下|别的|只|光|就))(?=.*(?:就|只|光|单|动|改|调).{0,6}(?:一个|一项|这项|一样))(?=.*(?:不动|固定|不变|锁|只|光|其余))','每次只改变一个参数'),
         (r'(?=.*(?:估|预测|算|模拟|跑))(?=.*(?:实[测际]|真的|真实|观测))(?=.*(?:吻合|差不[了多]|差得不|不大|对得|很近|挺准|接近|贴|没差|不远|相近))','预测值与实测值较为接近'),
         (r'(?=.*(?:数据|样本|观测|记录|资料))(?=.*(?:少|不够|有限|不足|没几个|几个|太小))(?=.*(?:不敢|谨慎|别|不能|不好|说|下结论|小心|保守))','由于样本量较小'),
         (r'(?=.*(?:参照|基[准线]|对照|比一比|比比|垫底|垫个底))(?=.*(?:简单|朴素|容易|粗略|最基础))','先用一个简单模型'),
         (r'(?=.*(?:上[一个面]*[一问题步]|前面|前头|第一问|前一问))(?=.*(?:下一|接着|接下来|这[一问步]|往下|输入|第二问|代入|拿来用|接上))','上一问的结果作为这一问'),
         (r'(?=.*(?:一起|一块|同时|同涨|同步|同向))(?=.*(?:不能|不代表|不意味着|不一定|未必|不等于|不见得|不说明|没法))(?=.*(?:导致|造成|因果|带动|带着|影响|引起|谁))','两者通常同向变化'),
         (r'(?=.*(?:约束|限制|条件))(?=.*(?:省钱|少花|花.*少|成本.*低))','使总成本尽可能低'),
         (r'(?=.*(?:单位|量纲))(?=.*(?:不[一样同]|有别|统[一]|一致|没法|可比))','不同单位的指标'),
         (r'(?=.*(?:简化|复杂|好算|省事|方便算))(?=.*(?:先不|撇开|忽略|暂不|不考虑))','我们暂时忽略'),
         (r'(?=.*(?:测试|没见过|新数据|换.*数据))(?=.*(?:准|好|高|不错))(?=.*(?:差|不行|拉了|不灵|低|不准))','在新数据上表现较差'),
         (r'(?=.*(?:换|别的|其他|另外|外推|推广|其它|跨|别处|别地|新场景|其他地区))(?=.*(?:地方|地区|城市|国家|场景|样本|数据|人群|领域|范围|适用|套用))(?=.*(?:不好说|没准|很难|不敢|不能|不能保证|不一定|不好使|未必|不见得|说不准|不确定|不保证|别直接|没把握|有限|够呛|不行|失效))','结果未必适用于'),
         (r'百分点','百分点'),
         (r'相关.*(?:不|无法|不能).*因果','因果关系')]:
            if re.search(query,text):special.append(label)
        results=[]
        for i in self.normal:
            p=self.items[i]
            a,b=self.look[i];f=self.flags[i]
            if self.g[i] and conflict(p['zh'],special,flag,f,text):continue
            hit=sorted((x for x in self.tags[i] if flat(x) in t and flat(x)),key=len,reverse=True)
            slot,shape=extract(p,self.g[i],s,self.lex) if self.g[i] else ({},False)
            sc=float(score[i])
            oral_reason=''
            if i<self.n:
                if t in self.orals[i]:sc+=.83;oral_reason='口语匹配'
                elif oral is not None and oral[i].max()>.37:
                    oral_reason='近似说法 · '+p['queries'][int(oral[i].argmax())]
            for label in special:
                if label in p['zh']+p['tags']:sc+=.72
            if hit:sc+=min(.24,.03*len(hit[0])+.05*len(hit))
            if t and len(t)>=2 and (t in a or t in b):sc+=.22
            if t in (a,b):sc+=1.2
            if flag and f:
                sc+=.28 if f==flag else (-1.5 if flag[:2]==f[:2] or (flag[:2] in ('降低','提高') and f[:2] in ('降低','提高')) or flag[-2:]==f[-2:] else 0)
            if shape:sc+=1.67+.23*sum(bool(v['en']) for v in slot.values())
            elif self.g[i] and not self.g[i][1]:sc+=.052
            if '百分点' not in text and '百分点' in p['zh'] and '个点' not in text:sc-=.32
            if len(self.g[i][1] if self.g[i] else [])>1 and not shape and '线性插值' in special and not re.search(r'不超过|最多|以内|以下|上限',text):sc-=.46
            if text and len(text)>=2 and p.get('title') and t in flat(p['title']):sc+=.32
            if flag and f and flag!=f and flag!='转折' and f!='转折' and p['kind']=='frame':sc-=.35
            reason='句式吻合' if shape else oral_reason or ('、'.join(hit[:2]) if hit else ('字面匹配' if t and (t in a or t in b) else ''))
            evidence=bool(shape or hit or oral_reason or t and (t in a or t in b) or any(k in p['zh']+p['tags'] for k in special))
            level='match' if shape or sc>.47 and evidence else 'related' if sc>.27 and (evidence or lexical[i]>.075 or sc>.54) else 'weak'
            results.append((sc,dict(id=p['id'],fields=slot,reason=reason,level=level)))
        results.sort(key=lambda z:-z[0])
        # All occurrences remain available under paper/award filters. Indices refer to
        # the same version of the ordered source bank loaded once by the client.
        raw=score[self.n:self.stop].copy()
        if len(t)>1:
            for k,(a,b) in enumerate(self.look[self.n:self.stop]):
                if t in a or t in b:raw[k]+=.46
        return {'text':original,'mode':mode,'hits':[r for _,r in results],
                'usage':self.usage.rank(text,raw,q),
                'sources':np.argsort(-raw,kind='stable').tolist(),'strong':int((raw>.18).sum())}
    def interpret(self,text,model,chosen=None):
        if not isinstance(text,str) or not text.strip() or len(text)>500 or not isinstance(model,str):raise ValueError('请提供单句及本机模型')
        base=self.rank(text)
        result=self.usage.explain(text,model,base['usage']['order'],chosen)
        refined=self.rank(result['meaning'][:500]) if result['meaning'] and result['english'] else base
        if refined is not base:
            lookup=self.model
            if lookup is not None:
                from app.vector import norm
                q=norm(encoded(text)*.2+encoded(result['meaning'])*.5+encoded(result['concepts'])*.95+encoded(result['english'][0])*.35)
                raw=lookup['y'][self.n:self.stop]@norm(q-lookup['cy'])
                refined['usage']=self.usage.rank(result['concepts']+' '+result['meaning']+' '+result['english'][0],raw,q)
                # Retain direct phrase hits when a paraphrase loses a distinctive expression.
                order=refined['usage']['order']
                for k in reversed(base['usage']['order'][:2 if base['usage']['best']>1 else 1]):
                    order.remove(k);order.insert(0 if base['usage']['best']>.7 else 1,k)
        return dict(version=self.version,**result,usage=refined['usage'])
    def query(self,text):
        if not isinstance(text,str):raise ValueError('请提供中文概念或句子。')
        return dict(version=self.version,parts=[self.rank(s) for s in units(text)])

@lru_cache(maxsize=1)
def _index(stamps):return Index()
def index():
    return _index(tuple(path.stat().st_mtime_ns if path.exists() else 0 for path in (*FILES,HERE/'usage_model.npz')))
