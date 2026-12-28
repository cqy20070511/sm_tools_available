"""Build the per-occurrence bilingual concordance from cached local PDF text."""
import json,re,collections,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'tmp/mt'
W=ROOT/'writing'
sys.path.insert(0,str(ROOT))
def read(p):return json.loads(p.read_text('utf-8-sig'))
def digest(en):return hashlib.sha256(en.encode()).hexdigest()
def rules():
    for line in [s for name in ('constructions.txt','more_usage.txt') if (W/name).exists() for s in (W/name).read_text('utf-8-sig').splitlines()]:
        if line.startswith('@'):group=line[1:];continue
        if not line.strip() or line.startswith('#'):continue
        reg,label=line.rsplit('|',1)
        yield re.compile(r'(?<!\w)(?:'+reg+r')(?!\w)',re.I),group,label
def words(zh):
    s=zh.strip().replace('培训数据','训练数据').replace('培训集','训练集').replace('敏感性分析法','敏感性分析').replace('型号','模型')
    s=s.replace('变化系数','变异系数').replace('Monte Carlo','蒙特卡洛').replace('培训样本','训练样本')
    s=re.sub(r'(?<!\d),|,(?!\d)','，',s)
    s=re.sub(r'\s*([，。])\s*',r'\1',s)
    s=re.sub(r'(?<=[一-龥])[:;]','，',s)
    s=re.sub(r'(?<=[\u4e00-\u9fff]) +(?=[\u4e00-\u9fff])','',s)
    return s.rstrip(' 。.')+'。'
verb_map="""use 采用 predict 预测 analyze 分析 find 发现 consider 考虑 obtain 得到 determine 确定 calculate 计算 represent 表示 provide 提供 increase 提高 establish 建立 affect 影响 develop 构建 include 包含 indicate 表明 propose 提出 assume 假设 change 改变 reduce 降低 influence 影响 reflect 反映 compare 比较 improve 改善 measure 衡量 set 设定 build 建立 select 选取 require 需要 choose 选择 achieve 实现 apply 应用 introduce 引入 divide 划分 define 定义 combine 结合 evaluate 评价 estimate 估计 identify 识别 simulate 模拟 reach 达到 solve 求解 ensure 确保 describe 描述 construct 构建 conduct 开展 observe 观察 quantify 量化 add 加入 perform 执行 maintain 维持 decrease 减少 adopt 采用 present 给出 discuss 讨论 optimize 优化 denote 表示 enhance 增强 simplify 简化 address 处理 adjust 调整 collect 收集 explore 探究 vary 调节 utilize 利用 fix 固定 study 研究 suggest 提出 reveal 揭示 assess 评估 model 建模刻画 incorporate 纳入 recommend 建议 fit 拟合 employ 采用 test 检验 design 设计 demonstrate 展示 control 控制 derive 推导出 generate 生成 illustrate 说明 create 创建 extend 扩展 infer 推断 limit 限制 integrate 整合 explain 解释 implement 实施 capture 刻画 support 支持 update 更新 offer 提供 minimize 最小化 maximize 最大化 eliminate 消除 balance 权衡 contain 包含 produce 产生 report 报告 distribute 分配 verify 核实 avoid 避免 keep 保持 classify 分类 exclude 排除 remove 剔除 normalize 归一化 validate 验证 standardize 标准化 compute 计算 characterize 描述特征 specify 指定 implement 实现 select 选择 incorporate 纳入 summarize 概括 examine 考察 rank 排序 forecast 预测 ignore 忽略 modify 修改 introduce 引入 convert 转换 investigate 研究 derive 推导 assign 分配 optimize 优化""".split()
VERBS=dict(zip(verb_map[::2],verb_map[1::2]))
GUIDE={}
for line in (W/'verbs.txt').read_text('utf8').splitlines():
    if line.strip():
        verbs,hint=line.split('|')
        for v in verbs.split():GUIDE[v]=hint
def phrases(s,tokens,chunks,patterns):
    spans=[]
    for reg,g,zh in patterns:
        for m in reg.finditer(s):
            text=m[0].strip()
            text=re.sub(r' (?:the|an?)$','',text,flags=re.I) if re.match(r'we |this paper ',text,re.I) else text
            pos=s.find(text,m.start())
            if not text or re.search(r'[.;!?]|,\s.*,\s',text) and not re.search(r'\bfig\.|[0-9]\.',text,re.I):continue
            spans.append((pos,pos+len(text),g,zh))
    # An observed predicate and its actual direct object, including intervening determiners.
    # Keep the verb lemma in the hint so the reader can reuse the collocation.
    for a,b,i in chunks:
        root=tokens[i]
        if root[5]!='dobj' or root[3]!='NOUN' or b-a>7:continue
        h=root[6];verb=tokens[h];v=verb[2]
        if h+1!=a or verb[3]!='VERB' or v not in VERBS:continue
        val=s[verb[1]:tokens[b-1][1]+len(tokens[b-1][0])]
        if not re.fullmatch(r'[A-Za-z -]{7,65}',val):continue
        if re.search(r'\b(?:not only|both|either|neither)\b',val):continue
        spans.append((verb[1],verb[1]+len(val),'',GUIDE.get(v,v+' + 名词短语，可换成自己要'+VERBS[v]+'的对象')))
    picks=[]
    for a,b,g,zh in sorted(spans,key=lambda x:(x[0]-x[1],not x[2],x[0])):
        if any(a>=l and b<=r for l,r,_,_ in picks):continue
        picks.append((a,b,g,zh))
    return [(s[a:b],zh,g) for a,b,g,zh in sorted(picks)]
def skeleton(frame,cache,edited):
    if not frame:return
    en,examples=frame
    if en in edited:
        polished=edited[en]
        return dict(en=polished['en'],zh=polished['zh'],names=examples,edited=True)
    if re.search(r'(?:\b(?:and|or|with|of|for|that|to|be|at|in|is|are|a|the|from|on)\.|^(?:Here|So|And|Then|Now|It|There|That|He|She|They|As we know)\b| [a-z]{1,3}ion\b|methioned|(?:a|an|the|our) [XYZMN]\b|[XYZMN] [XYZMN]\b|\b(?:very|obviously|get|got|actually|obvious|easy|clearly|simply|definitely|obvious|just|clearly|surely|certainly|aforementioned)\b)',en):return
    if len(examples)>4 or max(map(len,examples))>60 or len(en.split())<6:return
    for z in cache[en]:
        z=z.replace('ｘ','X').translate(str.maketrans('ｙｚＸＹＺＭＮ','yzXYZMN'))
        if sorted(re.findall('[XYZMN]',en))!=sorted(re.findall('[XYZMN]',z)):continue
        if re.search(r'[a-zA-LOR-W]|\d|([^\s]{2,8})\1\1|[XYZMN]\s*[XYZMN]|兹|甲硫|[()【】]',z) or len(re.findall('[一-龥]',z))<4:continue
        if re.search(r'\b(?:not|no|never|cannot|without)\b',en) and not re.search('未|没|不|无|非|缺',z):continue
        return dict(en=en,zh=words(z),names=examples)
def run():
    rows=read(ROOT/'tmp/source_rows.json')['rows']
    mt={x['key']:x for x in map(json.loads,(D/'translations.jsonl').read_text('utf8').splitlines())}
    notes={(x['paper'],x['page'],x['n']):x for x in read(W/'pair_notes.json')}
    masks=read(D/'mask.json');cache=read(D/'frames_zh.json')
    edits={x['src']:x for x in read(W/'scaffold_notes.json')} if (W/'scaffold_notes.json').exists() else {}
    if (ROOT/'tools/polish_mt.py').exists():from tools.polish_mt import polish
    else:polish=lambda en,z:z
    patterns=list(rules())
    reviewed={}
    for src in sorted(W.glob('review_*.json')):
        for ident,items in read(src).items():
            assert ident not in reviewed,ident
            reviewed[ident]=items
    corrections=read(W/'source_corrections.json') if (W/'source_corrections.json').exists() else {}
    result=[]
    with (D/'parses.jsonl').open(encoding='utf8') as pf:
        for r,masked,parsed in zip(rows,masks,pf,strict=True):
            en=r['en'];key=digest(en);translation=mt[key];zh=words(polish(en,translation['zh']))
            note=notes.get((r['paper'],r['page'],r['n']))
            terms=phrases(en,*json.loads(parsed),patterns)
            ident='p'+r['paper']+'-'+str(r['page'])+'-'+str(r['n'])
            for a,b in reviewed.pop(ident,[]):
                assert a and b and a in en,(ident,a)
                if not any(t[0]==a for t in terms):terms.append((a,b,''))
            if ident in corrections:zh=corrections.pop(ident)
            obj=dict(key=key,zh=zh,bits=[[a,b] for a,b,g in terms],group=next((g for a,b,g in terms if g and g!='衔接与总结'),''))
            frame=skeleton(masked,cache,edits)
            if frame:obj['frame']=frame
            if note:obj.update(zh=note['zh'],group=note['group'],checked=True,note=note['note'])
            else:
                caution=[]
                if sorted(re.findall(r'\d+',en))!=sorted(re.findall(r'\d+',zh)) or en.count('%')!=zh.count('%'):caution.append('数字或单位')
                if re.search(r'\b(?:not|never|no|cannot|without)\b',en,re.I) and not re.search('未|没|不|无|非|缺|除|否|忽略|避免',zh):caution.append('否定关系')
                if translation['score']<-1.3 or len(re.findall('[一-龥]',zh))<4 or re.search(r'([^\s]{3,})\1\1',zh):caution.append('术语或断句')
                if caution:obj['caution']='、'.join(caution)
            result.append(obj)
    assert not reviewed and not corrections,(list(reviewed)[:3],list(corrections)[:3])
    (W/'source_bank.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in result),'utf8')
    print(len(result),'covered',sum(bool(x['bits'] or x.get('frame')) for x in result),'phrases',sum(len(x['bits']) for x in result),'templates',sum('frame' in x for x in result),'caution',sum('caution' in x for x in result))
if __name__=='__main__':run()
