"""Keep the reading copy separate from the indexed evidence and command reference."""
from pathlib import Path
import json,re
from app.reading import ROOT

def collections(directory):
    result={}
    for p in sorted((ROOT/directory).glob('*.json')):
        for k,d in json.loads(p.read_text('utf-8-sig')).items():
            if k in result:raise ValueError('重复条目 '+k+'，检查 '+p.name)
            result[k]=d
    return result

def guide_for(key):
    if key:
        for path in (ROOT/'corpus/guides').glob('*.json'):
            data=json.loads(path.read_text('utf-8-sig'))
            if key in data:return data[key]
    return None

def markdown(info):
    d=info['guide']
    lines=['# '+d['title'],'']
    if info['key']:lines+=[info['key']+'　'+info['title']+'　·　赛题导读','']
    if d.get('notice'):lines+=['> '+d['notice'],'']
    lines+=[d['lead'],'','**思路**　'+d['route'],'']
    for part in d['parts']:
        lines+=['## '+part['title'],'',part['body'],'']
    lines+=['## 在论文里把答案讲完整','',d['finish'],'']
    if info['ranking']['case']:
        c=info['ranking']['case'];lines+=['[核对原题]('+c['url']+') · [官方题库入口]('+c['official']+')','']
    lines+=['逐句原文、依据、方法备选与资料另存于 [查证附册](evidence.md)。','']
    return '\n'.join(lines)

# A card carries only one intent. One sentence can demand both a forecast
# and a decision based on it, so read the relevant verbs from the rows too.
ROUTES={
    'predict': r'\b(?:predict|forecast|project)(?:s|ed|ing|ion|ions)?\b|\bestimate\b.{0,55}\b(?:next|future|coming)\b|预测|预报|预估未来|未来.{0,9}趋势|(?:估计|估算|推算).{0,9}(?:明年|未来|下(?:一)?个?[年月周季])',
    'estimate': r'\b(?:estimat\w*|infer|reconstruct|calibrate|recover|relationship between|fit a|impact of|effect of)\b|反演|反推|估算|估计|推算|推断|拟合|关系|影响因素|量化.{0,15}影响',
    'simulate': r'\b(?:simulat\w*|evolve|dynamics?|continuous.time|discharge|evolution|trajector\w*)\b|模拟|仿真|演变|演化|连续时间|随时间|动态模型|机理',
    'optimize': r'\b(?:optimi[sz]\w*|minimi[sz]\w*|maximi[sz]\w*|allocat\w*|rebalanc\w*|best (?:plan|location|route)|schedule|lowest|cheapest|smallest|roster|choose|select|place (?:exactly|\d+)|derive a .{0,20}rule)\b|优化|最优|最小化|最大化|成本最低|最省|最短|调度|排班|调运方案|配置方案|分配|选址|安排|计划|重排|指派|增容|降低.{0,6}(?:支出|费用|成本)',
    'compare': r'\b(?:compar\w*|rank(?:ing)?|contrast|trade.off|prioriti[sz]e|which .{0,30}better|benchmark)\b|比较|对比|排序|排名|权衡|评价|评选|优劣|基准|折中|评估',
    'network': r'\b(?:roads?|detours?|routes?|networks?|nodes?|bridges?|travel times?|connections?|junctions?|shortest path)\b|路网|网络|路径|通行时间|道路|绕行|路段|节点|断路|线路增容',
    'policy': r'\b(?:recommend\w*|advise|policy|policies|intervention|propose a plan|suggest|should .{1,40}adopt)\b|建议|干预|措施|政策|实施方案|管理方案|对策',
    'classify': r'\b(?:classif\w*|flag|detect\w*|cluster\w*|segment\w*|screen for|anomal\w*|distinguish|identify .{0,30}(?:risk|fraud))\b|分类|判别|分群|聚类|预警|风险识别|识别.{0,9}(?:异常|风险)|异常检测',
    'spatial': r'\b(?:maps?|spatial|locations?|geograph\w*|hotspots?|where (?:to|should)|site selection|depots?|choose lots)\b|选址|空间|地理|热点|分布图|区域差异|位置|相邻|邻居',
    'check': r'\b(?:uncertaint\w*|intervals?|robust\w*|validat\w*|sensitiv\w*|accuracy|errors?|reliab\w*)\b|区间|稳定性|鲁棒性|敏感性|不确定|稳健|精度|误差|检验|验证',
}
_VERBS={k:re.compile(s,re.I) for k,s in ROUTES.items()}
_DELIVERY=re.compile(r'备忘录|建议信|建议书|致.{1,15}信|(?:政策)?简报|宣传页|新闻稿|海报|非技术.{0,8}报告|\b(?:memos?|memorandum|briefing|policy brief|leaflet|poster|one.page (?:letter|report|summary)|letter to|press release|handout)\b',re.I)
_LIMIT=re.compile(r'不得|上限|最低限|不超|不少于|不低于|至多|至少|最多|预算|限于|仅允许|必须|禁止|\b(?:budget|at (?:most|least)|no (?:more|less) than|must|cannot|limited to|do not|(?:above|below|under|within|maximum|minimum)\s*[$£€]?\d)',re.I)
_MATERIAL=re.compile(r'附件|附表|数据|观测|记录|样本|已知|已有|表中|见表|给定|历史|问卷|\b(?:data(?:sets?)?|surveys?|attachment\w*|provided|measurements?|records?|historical|observations?|sensors?|input|file gives|are available|are given)\b|\.(?:csv|xlsx)\b',re.I)
_NOISE=re.compile(r'^(?:\d{4}\s*)?(?:[IM]CM(?:\s+Problem\s+[A-FYZ])?|problem [A-FYZ]|requirements?|your tasks?|任务|建模要求|问题|page \d+ of \d+)\s*[:：.。]?$|^.{0,10}(?:©|copyright)|^https?://',re.I)
_NEGATIVE=re.compile(r"\b(?:do not|must not|need not|should not|no need to|not asked to|not required to|don['’]t)\s+[^,.;:?!]*|(?:不要|无需|不必|禁止|不得|不需要)[^，,。；;！？]*",re.I)

def _cite(row,limit=95):
    # Don't let a pasted link, image or HTML element change the guide.
    s=' '.join(row['text'].split()).translate(str.maketrans('[]<>\x60','［］＜＞｀'))
    if len(s)>limit:
        excerpt=s[:limit]
        if excerpt[-1].isascii() and ' ' in excerpt[limit//2:]:
            excerpt=excerpt.rsplit(' ',1)[0]
        s=excerpt+'…'
    return f"“{s}”（{row['id']}）"

def _clues(info):
    cards={v['row']:v['intent'] for v in info.get('cards',())}
    boundaries={r['id'] for r in info.get('scope',{}).get('evidence',())}
    topics=[]; duties=[]; limits=[]; delivery=[]; links={}
    for r in info['rows']:
        kind=r['kind']; s=r['text'].strip()
        # 可选 can describe the alternatives, instead of introducing a prompt.
        if kind=='optional' and re.search(r'^(调整|请|求解|展示|设计|比较).{1,100}可选的.{0,8}方案',s):
            kind='task'
        if not s or kind in ('format','optional') or _NOISE.search(s):
            continue
        deliver=kind=='deliverable' or bool(_DELIVERY.search(s))
        if deliver:
            delivery.append(r)
        if kind=='constraint' or r['id'] in boundaries or _LIMIT.search(s):
            limits.append(r)
        # A caution about data permission is not itself an analysis question.
        # Mixed sentences ("Use only the data to predict ...") still count.
        body=_NEGATIVE.sub('',s)
        if deliver:
            body=_DELIVERY.sub('',body)
        cues=[k for k,pattern in _VERBS.items() if pattern.search(body)]
        dispatch=bool(re.search(r'决定.{0,45}出发|减少.{0,15}上车|(?:何时|几点|出发时刻).{0,20}(?:发车|出发)|\bdispatch\b',body,re.I))
        if dispatch and 'optimize' not in cues:
            cues.append('optimize')
        if re.search(r'给.{1,12}写.{0,12}建议|write .{0,35}advice',s,re.I) and not deliver:
            delivery.append(r)
        if not cues and (deliver or r['id'] in boundaries or kind=='constraint'):
            continue
        topics.append(r)
        if kind=='title':
            continue
        explicit=bool(re.search(r'(?i)\b(?:predict|forecast|recommend|simulate|estimate|compare|classify|optimi[sz]e|determine|develop|design|model the|propose|calculate|identify|infer|recover|advise|choose|select|derive|must place)\b|请|预测|求解|给出|设计|比较|构建|提交|需展示|估算|估计|评估|[?？]',body))
        if kind!='task' and not explicit and not dispatch:
            continue
        if not cues and (not explicit or re.search(r'没有.{0,5}问题|未提供.{0,5}问题|no task|no question',s,re.I)):
            continue
        if not cues and cards.get(r['id']) in ROUTES and not info.get('ranking',{}).get('low_evidence') and not _NEGATIVE.search(s):
            cues=[cards[r['id']]]
        if cues or explicit:
            duties.append(r)
        for k in cues:
            links.setdefault(k,[]).append(r)
    return topics,duties,limits,delivery,links

def _matches(text,pattern):
    return bool(re.search(pattern,text,re.I))

def _measure(text):
    """An illustrative unit, never a claim about the units of an unseen file."""
    for pat,what,unit in (
        (r'用电|耗电|电力|电量|电网|电负荷|\b(?:electricity|power demand|electric load|energy consumption|grid load)\b','用电量','万千瓦时'),
        (r'用水|供水|\bwater (?:consumption|usage|demand)\b','用水量','立方米'),
        (r'降雨|降水|rainfall|precipitation','降水量','毫米'),
        (r'奖牌|medals?','奖牌数','枚'),
        (r'客流|乘客|公交|地铁|passengers?|ridership|subway','客流量','人次'),
        (r'游客|旅游|访客|景区|touris\w+|visitors?','游客量','人次'),
        (r'排放|emissions?','排放量','吨'),
        (r'产量|yield|harvest','产量','吨'),
        (r'候鸟|migratory birds?','候鸟数量','只'),
        (r'未到场|未出席|no.show','未到场人数','人'),
        (r'种群|野生动物|wildlife|animal population','种群数量','个体'),
        (r'人口|\bpopulation\b','人口','人'),
        (r'销量|销售量|sales volume','销量','件'),
        (r'订单|orders?','订单量','单'),
        (r'需求|demand','需求量','个单位'),
    ):
        if _matches(text,pat):
            return what,unit
    return '待预测的量','个单位'


# Return one worked scene with a small dependency chain. Each stage lists the
# questions it illuminates. The caller binds these names to actual R ids.
def _forecast(text,keys):
    y,u=_measure(text)
    base='去年同期' if _matches(text,r'同期|季节|每月|月度|季度|seasonal|month|quarter') else '上期'
    span='下一期'
    if _matches(text,r'下(?:一)?个?季度|next quarter'):
        span='下个季度'
    elif _matches(text,r'下(?:一)?个?月|next month'):
        span='下个月'
    elif _matches(text,r'下(?:一)?周|未来一周|next week'):
        span='下一周'
    elif _matches(text,r'明年|下一年|next year'):
        span='明年'
    words={'one':'一','two':'两','three':'三','four':'四','five':'五','six':'六','seven':'七','eight':'八','nine':'九','ten':'十','twelve':'十二'}
    number=re.search(r'\b('+'|'.join(words)+r'|\d+)[ -](hour|day|week|month|year)s?\b',text,re.I)
    if number and (number[0]+' projection' in text or _matches(text,r'next '+re.escape(number[0])+r'|'+re.escape(number[0])+r' .{0,25}(?:projection|forecast)')):
        unit={'hour':'小时','day':'天','week':'周','month':'个月','year':'年'}[number[2].lower()]
        span='未来'+words.get(number[1].lower(),number[1])+unit
    period=re.search(r'未来\s*[一二三四五六七八九十\d]+\s*个?(?:季度|月|年|星期|周|天|日|小时)',text)
    if period:
        span=period[0]
    calendar=('如果表里每月一行，先弄清是要三个月各自的预测，还是整季合计。后者要把三个月合起来再算一次误差。' if span=='下个季度' else
              '若要一次报多期，第一期以后也只能用当时已知的信息。把每个提前期的误差分开记。')
    weather='比如天气只能取当时已发布的预报，事后测到的气温留给复盘。' if _matches(text,r'天气|气温|temperatur|weather') else '事后才公布的解释变量也要遮住。'
    last=('接着用过去很多次回测的误差给出范围。假如同一提前期的有符号误差（实测减预测）中间 90% 落在 −4 到 6，'
          f'下一次仍报 97 时，相应的范围就是 93 到 103 {u}。这个比例只是演示，另留一段历史数一数有多少实测值真的落在里面。')
    if 'policy' in keys:
        last+='若要评价一项干预，再以同一个起点分别计算维持现状与采取措施的结果。两者的差别依赖干预假设，不能直接用预测误差当作政策效果。'
    if y=='未到场人数':
        last+='跨地点比较还得看预约总人数。若同样有 10 人缺席，100 个预约和 200 个预约对应的缺席率分别为 10% 和 5%。'
    return (f'{span}的{y}，能比照搬{base}报得更准吗？',
            '只看一条贴着历史数据的曲线，很难知道它能不能提前报准。可以找一次已经知道答案的旧预测，让两种办法站在同一天起跑。',
            [
                ('先遮住未来','predict',f'挑一个过去的预测日，把之后的记录折起来。{calendar}{weather}假设{base}的{y}是 90 {u}，直接照抄就是第一个可供比较的答案。','time_series'),
                ('让两种预测同时交卷','predict compare',f'在揭开记录前，再用拟好的模型报 97 {u}。揭开后看到实际是 100 {u}，照抄差 10，新办法差 3，这一次少错了 7 {u}。把预测日向后移，重新拟合再算。若优势只来自一次异常，就还不能说新办法更准。','time_series'),
                ('把偏差带到下一期','predict check policy',last,''),
            ],f'把{y}的预测日期、目标期、单位和基准误差放在同一张表。真实区间要按题目指定的覆盖水平重算，记录太少时直接说明限制。')

def _shortage(keys,what,unit,place,supply,action,trap,method):
    predict='predict' in keys
    decision=bool(keys & {'optimize','policy','simulate','compare'})
    first=(f'假设{place}有 10 {unit}{supply}，这批供给刚好全部用完。{trap}'
           f'若另有记录表明缺了 4 {unit}，实际{what}就是 10 加 4，合计 14 {unit}。没有这条线索时，先承认 10 只是下界。')
    steps=[('先找记录里消失的需求','estimate predict optimize',first,'')]
    if predict:
        steps.append(('用过去的一次高峰检验预测','predict check',
            f'把刚才的高峰留作检验，预先遮住结果。假设沿用上次的数会报 10 {unit}，只用当时可见信息的新模型报 12 {unit}。和 14 相比，两者分别少报 4 和 2。若只拿完成量 10 验证，反而会误以为照抄最准确。','time_series'))
    if decision or not predict:
        n='按预测的 12' if predict else '按刚才的 14'
        steps.append(('把缺口换成具体动作','optimize policy simulate compare',
            f'{n} {unit}准备，现有 10 {unit}，要{action} {2 if predict else 4} {unit}。'
            +(f'这样仍会缺 2 {unit}。若事先再留 2 {unit}的余量，恰好能应付这次高峰。' if predict else f'如果实际只能增加 2 {unit}，就还有 2 {unit}的缺口。')
            +'先核对新增供给从哪来、能否在高峰前到位，再把增加供给的代价和缺口造成的损失放在同一张表。',method))
        steps.append(('什么时候值得多准备','optimize compare policy check',
            f'仍看{place}。从 12 {unit}增加到 14 {unit}，假定每增加一个单位花 3 元，总共多花 6 元。'
            '若每满足一个额外需求可省 5 元，确实需要 14 时可省 10 元，若只需要 12 就一元也省不下。把两种情况都算给决策者看，尤其要标出会违反硬性要求的安排。','robust'))
    else:
        steps.append(('检查高峰是否总被低估','predict check',f'刚才的 2 {unit}偏差只是一次记录。逐次把高峰留到最后检验，把接近满负荷和供给宽裕时的误差分开。若前一组总是偏低，再复杂的预测也可能只学到了供给上限。','time_series'))
    return (f'{supply}刚好用完，{what}就算清了吗？',f'只看{place}的记录，可以知道已经满足了多少{what}。但在最忙的时候，没能得到服务的那部分常常不会留在表里。',
            steps,f'按地点和时段列出{what}、可用量与缺口。标清哪些来自原表、哪些需要估计，以及换一种缺口假设是否会改变结论。')


def _balance(text,keys):
    if _matches(text,r'batter(?:y|ies)|电池|放电|续航'):
        return ('电池还能撑多久，为什么同样的电量会有不同答案？',
            '剩余电量告诉你手里有多少能量。要把它换成时间，还得知道接下来每小时会用掉多少，使用方式会不会变。',[
            ('把读数换成剩余能量','simulate estimate','假设电池可用容量是 20 瓦时，读数 60% 对应 12 瓦时。若设备这一小时平均消耗 3 瓦，就用了 3 瓦时，接下来只剩 9 瓦时。用两次读数的差核对这一小时的平均功率。','system_dynamics'),
            ('从每小时的消耗推出耗尽时刻','simulate predict estimate','如果从起点起始终保持 3 瓦，12 除以 3 得 4 小时。若第一小时后功率升至 6 瓦，剩下 9 瓦时只能再支撑 1.5 小时，一共 2.5 小时。连续变化时就在每一刻按当时的功率扣减能量，直到第一次触及关机界限。','ode'),
            ('把起点和使用方式分开检验','check compare estimate','仍用后一种情形。若起始读数多 3 个百分点，能量多 0.6 瓦时，在后半程只够多用 0.1 小时，约 6 分钟。拿未参与估计的整段放电记录回放，检查真实误差是否远大于这 6 分钟。','sensitivity')],
            '报告起始电量、负载变化与关机界限。缺少分项功率记录时，只凭总电量下降无法分清每个部件各消耗多少。')
    water=_matches(text,r'reservoir|inflow|outflow|water (?:level|storage)|水库|库容|入流|来水|放水|水位|蓄水|限水')
    stock,unit,gain,loss=('库中存水','立方米','来水','放水') if water else ('系统内现有的量','个单位','新增量','减少量')
    first=(f'先拿一段已有记录试算，假设{stock}起初有 100 {unit}，期间{gain}是 8 {unit}，{loss}是 12 {unit}。'
           f'只计这两项，期末就有 100 加 8 减 12，剩下 96 {unit}。')
    first+=('若题表给的是每小时流量，先乘持续时间，不能把速率直接和存量相加。' if water else '把同一段的实测终值放在旁边。若对不上，逐项检查单位、漏项与计时。')
    if 'predict' in keys:
        first=f'做预测时，把之前的时段留给拟合，再用当时能看到的资料预报{gain}。'+first
    if water and _matches(text,r'外溢|溢出|漫顶|overflow|spill'):
        last=('若第一段蓄水上限为 95 立方米，原本的 96 会溢出 1，实际只剩 95，第二段结束就只剩 91。'
              '若上限改为 98，第一段不溢出，第二段仍剩 92。逐场暴雨统计发生过外溢的场次占比。这里按段末结算，若段内先涨后落，须缩短时间步以免漏掉峰值。')
    elif keys & {'policy','optimize','compare'}:
        last=(f'假设演练中另设的底线是 95 {unit}，第二段结束时已经低了 3。若第二段的{loss}可以调整，'
              f'从 12 减到 9 就能恰好达标。可一旦{gain}从 8 降到 6，结果又只剩 93。'
              '换一组不利条件重算，才能说明方案靠什么保证可行。')
    else:
        last=(f'第二段若只观测到净减 4 {unit}，也可能是新增 6、减少 10。'
              f'这两种解释都能给出同一个 92。找一项独立的{gain}记录来判别，找不到就把两种解释下的后续轨迹都留着。')
    return ('这一段的变化，怎样决定下一段的起点？' if not water else '来水和放水一起变，库里还能剩多少水？',
        '每段变化似乎不大，可它们会一段接一段地积累。把第一段的账算清楚，才知道哪些误差会跟着传下去。',[
        ('算清第一段的收支','predict estimate simulate',first,'system_dynamics'),
        ('把终点交给下一段','simulate predict',f'第二段从 96 开始。若{gain}和{loss}不变，期末就剩 92 {unit}。也可以倒着查，起点和终点的差应当等于两段累计净减少的 8。若速率会随状态改变，每段都要用新状态更新速率。','system_dynamics'),
        ('换一个条件重算','estimate compare optimize policy check',last,'robust' if 'optimize' in keys else 'sensitivity')],
        '先列各段的起点、变化和终点，再标出第一次违反原条件的时间。若题目要求连续变化，需把收支写成速率，并缩短计算步长检查结果。')

def _roads(text,keys):
    loss=_matches(text,r'封闭|中断|故障|失效|洪水|阻断|中断|close|fail|disrupt|flood|block')
    choice='optimize' in keys or 'spatial' in keys
    who='救护车' if _matches(text,r'ambulance|救护车|急救') else '车辆'
    last=('若另一个出发点到这里平时和断路时都要 7 分钟，平时从原点出发快 2 分钟，断路时反而慢 1 分钟。'
          '对所有目的地重复计算，按需求次数算平均时间，再单列最慢的一处。选几个站就用这几个站中最快可达的那个来服务每个目的地。' if choice else
          '若直达路段也关闭，这次就连 8 分钟的绕行办法都没有了。把完全到不了的目的地单列出来，别让这些记录从平均值里悄悄消失。按出行次数累加绕行时间，才能分清常用线路和偶尔使用的捷径。')
    return (f'{who}从哪里出发才快？' if choice else '少一段路，会让多少人多走多久？',
        '两点在地图上看着近，沿路走却未必快。可以拿一对起终点，把可走的路、每段的代价和变化后的结果连在一起。',[
        ('把地图换成分钟','network spatial optimize',f'假设{who}从甲到丙直达要 8 分钟，先到乙用 3 分钟，再从乙到丙用 2 分钟。只要方向允许而且中转没有等待，经乙就只要 5 分钟。先用这次手算核对路网里记录的方向和单位。','shortest_path'),
        ('断开一段再走一次','network check compare',('再演练题面提到的中断情形。' if loss else '把临时封路当作额外检验。')+'假设乙到丙暂时不能通过，经乙的 5 分钟方案随之消失。若只剩直达这条路，此时需要 8 分钟，损失为 3 分钟。原来走直达路的其他起终点未必有损失。','network'),
        ('再决定从哪里出发' if choice else '把绕行与失联分开','spatial optimize policy compare',last,'facility' if choice else 'network')],
        '把路线变化落实到受影响的地点、出行次数和所需时间。若还要安排多辆车连续服务，单次最短路只是路段成本，仍须核对载量、先后顺序和时间窗。')

def _vote():
    return ('只知道谁被淘汰，能倒推出多少观众票？',
        '名次给的是先后关系。即使评委分数完全公开，能排出同样名次的观众投票结果也可能有很多组。',[
        ('把淘汰写成一道不等式','estimate','假设只剩甲乙，评委份额是 60% 和 40%，两类票各占一半，合计较低者淘汰。设甲的观众份额为 x，乙就是 1 减 x。若甲出局且没有平局，必须有 0.6 加 x 小于 0.4 加 1 减 x，因此 x 小于 40%。','lp'),
        ('找两份都说得通的票单','estimate check','试填甲 10% 和 35%。前者让甲的综合份额为 35%，后者为 47.5%，两次都低于乙。淘汰结果无法分辨这两份票单。每一轮先报告可行范围，再解释额外假设如何从中选出一个数。','inverse'),
        ('把同一份票交给另一条规则','compare policy check','把评委权重提高到 75%，观众保留 25%。甲拿 10% 观众票时综合份额为 47.5%，拿 35% 时为 53.75%。只有第二份票会使去留翻转。固定票单换规则，才能看清结论到底有多依赖未知的观众支持。','sensitivity')],
        '用原题的合分、并列和淘汰条款替换示范规则。给出哪些轮次能重现、哪些判断在整个可行范围都成立，再按主办方重视的目标讨论取舍。')


def _other_story(text,keys):
    if 'classify' in keys:
        if _matches(text,r'聚类|分群|cluster|unsupervised'):
            return ('同一批对象，换一种量尺还会分在一起吗？',
                '没有现成的类别答案时，分组首先取决于什么叫相似。先用两个特征试一次，就能看到单位对分组的影响。',[
                ('选两列刻画差异','classify','假设三条记录甲、乙、丙，第一列依次是 0、10、0，第二列是 0、0、2。直接按平面距离比较，甲到乙为 10，到丙为 2，于是甲更接近丙。','clustering'),
                ('只改量尺再量一次','classify compare','把第二列的单位换小十倍，原来的 2 写成 20。甲到乙还是 10，到丙却成了 20，最近的对象换成乙。同一批对象没有改变，改变的是第二列对距离的贡献。','clustering'),
                ('检查分组是否经得住变化','classify check','若两列各自除以其极差，甲到乙和丙都为 1。这个平局提示我们，选定权重前不能只凭分组图下结论。重抽样、更换尺度，标记经常换组的对象。','sensitivity')],
                '用每组的代表性原始记录解释差别。若需要提出不同建议，说明对容易换组的对象采取什么处理办法。')
        return ('多发一次提醒，能少漏掉几个目标？',
            '判对的比例很高，仍可能漏掉最想找到的对象。把提醒名单交给负责复核的人，就能看到误报和漏判各自的代价。',[
            ('先算什么也不报的结果','classify predict','假设在一批有独立核验结果的 100 条记录里，只有 5 条确实符合目标。若全部判成普通记录，正确率已有 95%，但 5 个目标一个也没找着。正类定义必须先按原题确定。',''),
            ('把模型给出的名单逐条对上','classify predict','假设模型按一个预先选好的门槛发出 8 次提醒，其中 4 次属实。这样漏掉 1 个目标，多查 4 条，找回比例是 4 除以 5，即 80%，名单中只有一半属实。','logistic'),
            ('给最后一个目标标出代价','classify compare optimize policy check','降低门槛后再加 7 条，若正好补上最后一个目标，就要多查 6 条普通记录。判断多找一个是否值得，要看每次复核的成本和漏判后果。门槛先在验证集选定，再换一批独立记录查一次。','sensitivity')],
            '列出各个候选门槛下要查多少、漏掉多少，并交代真实标签从哪里来。缺乏可信标签时，不能声称已经验证过识别率。')
    if 'spatial' in keys:
        return ('平均数相同，重点区域也一样吗？',
            '同样的总量可能集中在一片，也可能分散在几处。先把位置放回数据，再决定是否应该连片处理。',[
            ('先对齐每个地方的分母','spatial estimate','设相邻四片区域各有一百个观测对象，记录的事件数依次为 1、1、9、9。共 20 次，平均每百个对象 5 次。若各地人数不同，先统一为每百个对象的频率。',''),
            ('沿相邻边走一遍','spatial network','只把左右相邻的区域连起来。三条边上两端数值的绝对差是 0、8、0，合计 8。若事件数依次换成 1、9、1、9，平均仍为 5，但三处差异合起来达到 24。','spatial'),
            ('再决定高值是否连成片','spatial compare policy check','第一张图里两个 9 挨在一起，第二张图里却隔开了。若把四片合成相邻两大区，第一张图得到每百个对象 1 和 9 次，第二张图只剩 5 和 5 次。检查重点区域是否随边界变化而消失。','sensitivity')],
            '把原始观测、归一后的地图和改变边界后的结果并排展示，没有观测的地方单独标记。')
    if 'optimize' in keys:
        return ('资源刚好够用时，先做哪一种安排？',
            '单项收益最高的办法也许一下就会用掉大半预算。把每种选择占用的资源列出来，才看得清一次选择会挤掉什么。',[
            ('把选择换成能数的份数','optimize estimate','先把题目里的可选动作缩成甲、乙两类。假设预算 10，每份甲花 6、带来 8 点收益，每份乙花 5、带来 6 点收益。设每种都可重复，只能整份选择。','milp'),
            ('挑两套都能执行的安排','optimize compare','先选甲就只剩 4，连一份乙都放不下，收益停在 8。改选两份乙恰好花 10，收益为 12。两份甲和一甲一乙都超支，所以在这个小例子里，两份乙确实最好。','milp'),
            ('只多给一点预算','optimize policy check','把预算从 10 改为 11，原来超支的一甲一乙现在正好可行，收益升到 14。可见只多一个单位就可能换掉整套安排。回到题面，只改变允许调整的条件，观察推荐何时改变。','sensitivity')],
            '把实际方案逐项带回预算、数量和其他原题限制。若只试过部分方案，就报告相对现行安排的改进和未搜索的范围。')
    if 'policy' in keys:
        tour=_matches(text,r'游客|旅游|景区|touris\w+|visitors?')
        site,indicator=('景区','高峰日拥堵时长（分钟）') if tour else ('试点','希望减少的事件数')
        return (f'{site}的数字改善了，怎样判断措施有没有帮上忙？',
            '同一时段，没执行措施的地方也可能出现变化。给试点找一个可比的参照，才能估量有多少改善可能来自共同趋势。',[
            ('先定一个能观察的结果','policy estimate',f'把{indicator}作为演练指标。假设一个{site}执行措施前是 100，执行后降到 80。虽然减少了 20，但还缺一个关键数字，假如没有执行，它今天会是多少？',''),
            ('找一个没有采取措施的参照','estimate policy compare','假设条件相近的另一处同期从 100 降到 85。若两处原本会有相同的变化，试点没有执行措施时也会降到 85。实际是 80，多降了 5。','causal'),
            ('看这 5 个单位是否可信','policy check','检查此前多个时段的走势。如果试点以前每期就比参照多降 5，今天的差异可能只是旧趋势。若措施把问题推到隔壁，隔壁也不再是合格参照。找不到可信对照时，把数字写成条件情景。','sensitivity')],
            '写清谁执行、谁承担成本、谁可能受损。给出观察多久、依据哪项结果决定继续或调整，并说明缺少什么资料会使效果无法判定。')
    if 'estimate' in keys:
        return ('同一个观测结果，能反推出唯一的答案吗？',
            '先把未知量放回产生记录的过程里。只要两种解释能生成相同的记录，单看拟合得有多准就分不出谁更可信。',[
            ('把可见的总量拆开','estimate','以“次数乘每次贡献”为例。假设两次观测之间总量增加了 12。若发生 3 次、每次贡献 4，模型就能完全重现记录。把原题中真正看得见的量和只靠推断的量分列。','inverse'),
            ('再造一种也说得通的解释','estimate compare','若发生了 4 次、每次贡献 3，结果仍然是 12。两种解释在这条记录上的误差都是零。此时只能确定乘积，单独报告其中一个参数会给读者错误的确定感。','inverse'),
            ('找一条能分清两种解释的记录','estimate check','假如另外一个时段能确认只发生 2 次，而且每次贡献不变，两种解释分别预期增加 8 和 6。用这条独立记录辨别。若测量误差足以盖住 2 的差距，还要继续保留两种解释。','sensitivity')],
            '按原题建立观测关系，明确哪些量能分别估计，哪些只能给范围。若要解释影响因素，先排除还有其他因素同时变动的可能。')
    if keys & {'compare','check'}:
        return ('怎样判断一个方案真的更好？',
            '两个方案在不同指标上各有优势时，可以先算愿意用多少代价换一点改善，再考虑要不要合成一个分数。',[
            ('先留下原始差别','compare check','假设方案甲每次花 10 元、耗时 8 分钟，乙花 14 元、耗时 6 分钟，两者均可行。选乙就是多花 4 元节省 2 分钟。先用原始单位表述这笔取舍。','multiobjective'),
            ('找出选择翻转的条件','compare check','只看这两项，多花的 4 元除以省下的 2 分钟，刚好是每分钟 2 元。若一分钟只值 1 元，甲的总折算代价为 18，乙为 20，选甲。若值 3 元，甲为 34，乙为 32，就会改选乙。','sensitivity'),
            ('检查底线会不会先排除一项','compare policy check','若另有每次最多花 12 元的硬限制，乙直接出局。即便有人愿花每分钟 3 元也无法执行。若没有这条限制，就应保留刚才的分界，说明不同偏好下为何有不同建议。','')],
            '回到实际评价指标，交代每项的单位、数值是越大越好还是越小越好、偏好来自谁，列出会改变推荐的条件。')
    return ('还缺哪一句，才能知道该交什么答案？',
        '目前还不能从这些文字里可靠地确定具体任务。可以先把能看见的记录和最后要交的答案分开，找到最值得补读的那句话。',[
        ('找出记录的单位','','假设手里只有“第一天 8，第二天 12”两行记录。先要确认两个数指的是同一个对象、同一单位、同样长的时段。题目没有交代时，就把这个疑点留下。',''),
        ('试着写出答案的形式','','同样的两行记录，问两天合计就答 20，问每天平均就答 10，问第二天比第一天多多少就答 4。三个计算都对，却各自回答不同问题。',''),
        ('确认还有什么不能推出','','若问题其实在问第三天会怎样，已有两天的数还不能决定答案。沿用第二天会报 12，延续每天增加 4 则会报 16。只有拿到任务和检验条件，才知道应该比较什么。','')],
        '先核对完整的小问、给定条件和交付要求，再决定要估算、比较还是提出方案。暂时不要把演练结果写进结论。')




def _thermal(text):
    distributed=_matches(text,r'导热|扩散|沿.{0,5}(?:长度|杆|板)|midpoint|along it|conduction|spread of heat')
    if distributed:
        return ('受热的一端已经很烫，中间还要等多久？',
                '温度从一处传到另一处需要时间。两端的读数可以限定边界，要估计中间升温的快慢，还得看相邻测点的温差。',[
            ('先看中间一个测点','estimate simulate','把一小段材料分成等距的左、中、右三点。假设同一时刻分别为 40、20、30 摄氏度。左边比中间高 20，右边高 10，两边推动中间升温的温差合计为 30 度。','pde'),
            ('从下一次读数倒推传热快慢','estimate simulate','在均匀材料、内部没有额外热源的一维演练里，下一步的升温等于合计温差乘一个系数。若中间升到 23 度，系数就是 3 除以 30，等于 0.1。热扩散率等于这个系数乘测点间距的平方再除以时间步长。用多个测点和时刻一起拟合，可减少单次读数误差。','inverse'),
            ('换一次加热过程作检验','predict estimate check','假设两端仍是 40 和 30 度。中间到达 23 度后，合计温差变为 24，下一步就到 25.4 度。若演练阈值为 25 度，首次越线在这两次读数之间。真实算例要代入原题的新边界和温度线，再缩小网格与步长复算。','pde')],
            '单列用于估计和用于检验的加热过程。说明一维近似、测点位置和温度误差会怎样改变首次越线的时间。')
    return ('什么时候会越过温度线？',
            '同样长的一段时间，内外温差越大，热量交换通常越快。先用一次已有记录估出这种变化有多快，再判断换个环境会发生什么。',[
        ('读出一次变化占温差的比例','estimate simulate','先假设环境稳定，内部温度均匀，暂时没有主动制冷或加热。室外 30 度，室内起初 10 度，过一段时间升至 12 度。这段时间缩小了 2 度温差，占原来 20 度温差的十分之一。','inverse'),
        ('保留比例，别照抄温升','simulate estimate predict','若每段都缩小剩余温差的十分之一，下一段从 12 度开始，只升 1.8 度，到 13.8 度。再下一段升 1.62 度，到 15.42 度。若演练阈值是 15 度，首次越线发生在第三段内。','ode'),
        ('换成更热的日子','compare optimize check','若室外改为 40 度，室内仍从 10 度起步，两段后依次到 13 度和 15.7 度，提前一段越线。真实记录中，开门、遮阳或日照变化都可能改变热量交换。把整天或整次事件留到最后检验，看看哪种变化最容易让时间算错。','sensitivity')],
        '使用题给时间间隔和阈值。若题面还要求比较设计，用同一组天气重算各设计的越线时长，另列改造费用和其他季节的代价。')

def _timed_outcome(text):
    if _matches(text,r'返修|失联|随访|寿命|尚未发生|删失|censor\w*|time to failure|follow.up'):
        return ('观察结束时还没发生，能算作永远不会发生吗？',
            '把每个对象放在自己的时间线上。观察满一年和只看了两个月的对象，都可能还没出事，但它们提供的证据长度不同。',[
            ('把起点挪到各自开始那一天','estimate compare','假设四台设备同时开始计时，第一台在第 3 个月首次返修，第二台在第 5 个月失去联系，第三台在第 9 个月首次返修，最后一台观察满一年也没有返修。','survival'),
            ('每次只看仍在观察的设备','estimate compare','第 3 个月四台还在观察，有一台返修，这一关通过的比例为 3/4。第 5 个月失联一台，不能算作返修，也不能保证它能坚持一年。第 9 个月只剩两台有记录，其中一台返修，通过比例为 1/2。','survival'),
            ('把两关连起来','compare check','估计一年仍未返修的比例为 3/4 乘 1/2，即 37.5%。这要求失联者与同条件下留下的人有可比的后续风险。若容易坏的设备更常失联，结果会偏乐观。可以再假设失联者全部返修或全部撑过一年，看看结论差多远。','sensitivity')],
            '按原题事件和观察期限重建时间线。分组画曲线时同步标出各时期还有多少对象在观察，样本稀少的尾部保留不确定范围。')
    if _matches(text,r'比赛|胜率|胜负|赢球|对阵|\bwinning|head.to.head|win probability|opponents?'):
        return ('面对不同对手，过去的胜率还能直接照搬吗？',
            '同样赢了六场，遇到的对手强弱可能完全不同。把双方放回同一场比赛来估计概率，再看新信息能否让这个概率更可靠。',[
            ('先留出没有见过的比赛','estimate predict','按开赛时间排列，最后几轮暂不打开。假设只用之前的胜负估出甲、乙的相对实力为 3 和 2。在没有平局的演练里，用甲的实力除以总实力，下一场甲的胜率就是 3/5，即 60%。','ranking'),
            ('只改变一个赛前条件','compare estimate predict','假设根据更早的比赛估计，主场会让甲的相对实力乘 1.5。若甲主场出战，甲的实力就变成 4.5，胜率为 4.5 除以 6.5，约 69%。两次计算必须使用同一场比赛和同一天以前的信息。','ranking'),
            ('按概率打分','check compare predict','若甲取胜，把胜记成 1，两次预测的平方误差约为 0.16 和 0.095。若甲输球，误差却约为 0.36 和 0.48。需要在全部留出比赛上比较平均误差，单场押中不能说明主场因素一定有用。','logistic')],
            '交代哪些比赛只用于最后检验、遇到新对手怎样处理，以及报六成把握的比赛里最终有多少真的取胜。')
    return ('今年属于哪一类，怎样影响明年的比例？',
        '每个对象都可能换状态。想知道一段时间后某类有多少，既要看原来有多少能留下，也要看有多少会从别处转进来。',[
        ('把同一个对象的相邻记录配对','estimate predict','为便于手算，先只分已达标和未达标两种。假设去年的 100 个对象里 40 个达标、60 个未达标。今年前一组有 32 个保持达标，后一组有 12 个新达标。两组转入达标状态的比例分别为 80% 和 20%。','markov'),
        ('用今年的比例接着算','estimate simulate predict','今年达标 32 加 12，共 44 个。若转移比例保持不变，下一年期望达标数为 44 乘 0.8 加 56 乘 0.2，得到 46.4。小数表示多次重复的平均水平。原题有更多状态时，每种状态都应单独保留。','markov'),
        ('换一个条件时重新估计比例','check compare estimate policy','若改用另一项维护措施，未达标转入达标的比例从 20% 改为 30%，从同一批 40 和 60 出发，第一年就变为 32 加 18，合计 50。真实比较要检验这些比例是否稳定。重复抽样时把同一对象的整条历史一起抽取。','bootstrap')],
        '按题给年限逐期更新，分别列出每种措施下的状态比例和范围。若很早以前的经历仍影响现在的变化，要检查只看当前状态是否足够。')


def _planning(text):
    if _matches(text,r'换班|排班|最久等待|排队|roster|waiting times?|waits|extra staff'):
        return ('多排一个人值不值，最忙的那段时间会告诉你什么？',
            '把一天的工作量除以人数，只能看出平均有多忙。若几个人恰好同时到，后面的人还是得等。',[
            ('按到达顺序排一次队','simulate estimate optimize','假设三项工作在第 0、2、4 分钟到达，每项耗时 6 分钟。一个人按先来先做的顺序，在第 0、6、12 分钟开工。各自开工时间减到达时间，得到等待 0、4、8 分钟。','queue'),
            ('只改这个班次的人数','optimize compare','增派一人，同一批工作在第 0、2、6 分钟就能开工。等待变成 0、0、2 分钟。若演练标准是不能等超过 5 分钟，原来有一项超时，现在一项也没有。','simulation_optimization'),
            ('把最挤的日子留到最后','check optimize policy','刚才三项工作说明多排一人能起作用，还不能保证每一天都合格。按整天留出记录，先在其余日子筛出合格且工资低的排班，再用留出的日子核对超时比例。把某一天特别拥挤时的表现单列。','robust')],
            '用题给时限替换演练标准，写明分母是全部工作还是某一天的工作。报告新增班次、工时、工资和最容易超时的时段。')
    if _matches(text,r'超载|逐车|装车|送达|vehicle routing|truck loads?|deliveries'):
        return ('货物装得下，能按时送到吗？',
            '把货物总重除以车辆载重只能知道大概要多少运力。真正执行时，每件货都得跟着某辆车，在规定时间交到目的地。',[
            ('先把货分给具体车辆','optimize','假设一车最多载 10 吨，三件不能拆分的货重 6、4、4 吨。总重 14 吨至少要两趟。把 6 吨和一件 4 吨放第一趟，另一件 4 吨单独走，两趟都没有超载。','milp'),
            ('沿第一趟走一遍','network optimize','若 8 点装好车，先送 6 吨那件要 20 分钟，再去送 4 吨那件还要 25 分钟。第二件要到 8 点 45 分才送到。假如它最迟 8 点 40 分交付，就晚了 5 分钟。装得下的组合还得重新排顺序。','route'),
            ('试一条能执行的路线','optimize compare check','若先送 4 吨那件只要 15 分钟，再走 25 分钟送 6 吨那件，后者允许 9 点前到，就能按时完成。还要为剩余那件货排第二趟，核准车辆返回和装卸时间后才可报总费用。','route')],
            '逐车写出所载货物、到离时间、每段载重和费用。一份完整可行的安排可给最低费用一个上界，声称最优还需要下界或求解证明。')
    if _matches(text,r'班次|渡轮|发船|出发时刻|sailings?|departure times?'):
        return ('提前开一班，能给大家省下多少等待？',
            '乘客在不同时间到，一张班次表要能回答每个人最早搭得上哪一班。只有算过这笔等待时间，才知道加一班的好处。',[
            ('把乘客按到达时间排好','simulate estimate optimize','假设 8 点整到 6 人，8 点 5 分又到 4 人。8 点 10 分一班可载 10 人，大家都能走。前 6 人各等 10 分钟，后 4 人各等 5 分钟，合计等了 80 人分钟。','queue'),
            ('试一张多一班的时刻表','optimize compare','若有两辆车或两艘船可以分别在 8 点 2 分、8 点 10 分发出，前 6 人只需各等 2 分钟。两组加起来等 32 人分钟，比原来少 48 人分钟。先查每班的容量和允许出发时间，再判断能不能这样开。','milp'),
            ('让多开一班的代价看得见','optimize compare policy','假设多开一班要花 24 元，节省 48 人分钟，相当于每省一人一分钟多花 0.5 元。把花钱更多且等待还更长的时刻表剔除，留下各有长处的选择，再试一轮集中到达的情景。','multiobjective')],
            '按班次列出发时刻、载客量、没能上车或上船的人数、等待和费用。不能提前出发的时段或资源已被占用的安排，要在计算节省前剔除。')
    if _matches(text,r'当期收益|座位|折扣票|remaining seats|discount outlets|release rule'):
        return ('最后一个位置，现在卖掉还是留给明天？',
            '今天能收的钱是确定的，明天可能卖得更贵，也可能空着。可以从最后一天倒着算，看看保留位置值多少。',[
            ('先看最后一天','estimate optimize','假设只剩一个位置。明天是最后一天，若有人来可收 100 元，没人来就没有收入。若有顾客的概率为 60%，留到明天的期望收入就是 60 元。','dynamic_programming'),
            ('倒回今天再选','optimize compare','今天有人愿意出 50 元。若只关心平均收入，留下位置的 60 元期望高过眼前的 50 元，值得等。若明天有人来的概率只有 40%，等待只值 40 元，今天就应出售。','dynamic_programming'),
            ('把同一个判断用在每一天','optimize check','在这个例子里，明天有人来的概率为 50% 时恰好打平。若还有多个位置，卖一个的代价就是未来多留一个和少留一个位置的期望收入差。把两条规则放在相同的需求序列上比较，空置和错失高价的情形都要记录。','simulation_optimization')],
            '按剩余时间和剩余位置交付一张行动表。估计需求时注意，卖完后观察不到的请求不能简单按零处理。')
    return ('眼前最合算的一步，会不会堵住后面的路？',
        '有些选择一旦做出，下一步能去哪、要花多少时间就跟着变了。把后面还能获得的收益一起带回来，今天的选择可能会不同。',[
        ('先算最后一步','optimize estimate','假设还有两周可安排。若第一周选甲，第二周最好的可行安排能收 10，但转场要花 6，净得 4。若第一周选乙，同样的第二周只花 1 转场，净得 9。先排除休整或时间不够的衔接。','dynamic_programming'),
        ('再回到第一步','optimize compare','第一周甲能收 8，乙只能收 6。只看本周会选甲。把第二周带回来，甲路线合计为 8 加 4 等于 12，乙路线为 6 加 9 等于 15，乙反而多得 3。','dynamic_programming'),
        ('计划临时改变时从哪里重算','optimize policy check','若第二周那一站取消，且没有替代收益，在第一周开始前就知道消息会改选甲。若到第一周结束才知道，已经发生的行程不能改，只能从当前所在地重排后续。把两种消息到达时刻分开报告。','robust')],
        '逐期列出地点、可用时间、转移费用和净收益。临时调整时固定已执行的部分，报告剩余机会与重新安排的代价。')

def _capacity(text):
    flow=_matches(text,r'库存|中转|转运|发货|shipping|warehouse')
    return ('哪一段多给一点运力，真的能让更多货到达？' if flow else '哪一处出故障，最终用户受到的影响最大？',
        '一条线路的能力取决于沿途各段。中间卡住了，光在起点增加供应也未必有用。',[
        ('顺着线路核对到达量','network estimate optimize','假设甲经乙向丙供给，甲到乙每段时间最多送 10 个单位，乙到丙最多送 6 个。丙需要 9 个。若暂不计损耗、在途时间和库存，沿这条线每段最多送到 6 个，还差 3 个。','flow'),
        ('再接一条备用线','network compare spatial','若另有甲直达丙的线路能送 2 个单位，合计就能送 8 个，缺口缩到 1。若乙失效，只能送到 2 个，缺口升到 7。逐处断开再恢复，记录每个目的地到底少收了多少。','network'),
        ('把改善用在卡住的那一段','optimize policy compare check','正常情况下，甲到乙的上限从 10 提高到 11 仍只能送到 8。提高乙到丙的上限到 7 就能满足全部 9 个。但乙完全失效时，多出的这一个单位帮不上忙，备用线才有用。区分平时增容和故障保障，才能说明钱该花在哪里。','flow')],
        ('按各站期初库存加实际到货减发货核对期末库存。把在途货物留到抵达那期入账，固定开通费和按量费用分列。' if flow else
         '列出正常和故障时各节点的未满足量，按原题的时延重新推算损失出现的时间。若要同时加固多处，重算组合效果，避免把同一份收益重复计入。'))

def _bus_dispatch(text):
    return (_matches(text,r'公交|巴士|班车|\bbus(?:es)?\b') and
            _matches(text,r'备用车|备车|加车|增开|加开|调度|发车|上不了车|未能上车|dispatch|spare|backup|extra buses|reserve buses|left behind'))

def _bus(text,keys):
    rain=_matches(text,r'暴雨|降雨|雨天|下雨|天气|rain\w*|weather|storm\w*')
    three=_matches(text,r'(?:三|3)\s*辆.{0,5}(?:备|公交)|(?:three|3)\s+(?:spare|extra|reserve|backup) buses')
    spare='三辆备用车' if three else '备用车'
    steps=[
        ('先数车开走后还在站台的人','predict estimate optimize',
         '假设早上 7 点半甲站排了 50 人，常规班车只剩 30 个空位。刷卡表上有 30 次上车，车开走后还剩 20 人。先查客流记录里有没有这 20 人。若只有刷卡数，只能确定至少有 30 人要上车。下一班再看见原来那 20 人，别把他们又算作新到的乘客。','queue'),
        ('把钟拨回上周再报一次','predict estimate check',
         '把刚才这个早高峰当作还没发生，先把这一周的实况收起来。假设照搬上周同一工作日会报 40 人，新模型报 48 人。和现场核实的 50 人相比，一个少报 10 人，另一个少报 2 人。逐周往后挪，分站点和时段记下误差。'
         +('天气也只能用发车决策前能看到的预报，单列雨天少报多少。' if rain else '特别看哪些站在客流最大时总是少报。'),'time_series'),
        ('把没上车的人数换成发车表','optimize network spatial compare',
         '把这次的 48 人预测拿来排车。甲站预计会剩 18 人，另设乙、丙两站会剩 16 和 9 人。'
         +('按题面三辆车的规模演练，' if three else '先拿三辆车演练，')
         +'假设每辆可再接 20 人，本轮只能赶到一站。从可出发的车场分别去三站，额外里程为 4、3、2 公里。若本轮最多多跑 8 公里，三站全去要 9 公里，超了。去甲、乙能接走 34 人，去甲、丙是 27 人，去乙、丙是 25 人。先发两辆去甲、乙，丙站还剩 9 人，第三辆待命。','milp'),
        ('暴雨来了，改派哪辆车？' if rain else '哪条新消息会让人改派？','policy optimize check',
         ('假设暴雨预报刚到，' if rain else '假设临发车时，')
         +'丙站预计滞留人数从 9 升到 19。保持原安排就会留下 19 人。若车还没开，把原去乙站的车改派到丙站，甲、丙合计可接走 37 人，乙站留下 16 人，少留 3 人且只多跑 6 公里。'
         '还要查能不能赶上。甲站若要在 7 点半接人，车程从 10 分钟增至 15 分钟，最迟出发时刻就从 7 点 20 分提前到 7 点 15 分。','robust')]
    if 'predict' not in keys and 'estimate' not in keys:
        steps.pop(1)
        steps[1]=(steps[1][0],steps[1][1],steps[1][2].replace('把这次的 48 人预测拿来排车。','若另一天甲站预计有 48 人排队，常规车仍有 30 个空位，'),steps[1][3])
    return (f'{spare}开往哪一站，才能让更少的人等下一班？',
        '早高峰的公交车来了。排在队尾的人看着前面的人一个个上车，轮到自己时，车满了。这个人没刷成卡，却恰好是调度员最想在客流表里找到的人。'
        +('要给下一周排车，先用逐站记录还原每个时段有多少人在等，再看从哪个车场出发能赶上。' if _matches(text,r'下周|下一周|next week') else ''),
        steps,'给调度员一张能照着执行的表，列出车辆、出发车场、发车时刻、到站时刻和额外里程。用未参与排车的整周客流回放，与不加车相比还剩几人、要多跑几公里。车场位置、可用座位、车程或里程上限如果缺失，就先列不同假设下的可行安排。')

def _scene(text,keys):
    if not keys:
        return _other_story(text,keys)
    if _bus_dispatch(text):
        return _bus(text,keys)
    if 'network' in keys and _matches(text,r'库存|转运|运量|流量|增容|供热|供电|容量|junctions?|transfer rates?|capacity|supply network'):
        return _capacity(text)
    if 'optimize' in keys and _matches(text,r'换班|排班|最久等待|排队|roster|waiting times?|waits|extra staff|超载|逐车|装车|送达|vehicle routing|truck loads?|deliveries|班次|渡轮|发船|出发时刻|sailings?|departure times?|当期收益|座位|折扣票|remaining seats|discount outlets|release rule|巡演|转场|演出团|重排|tour schedule') and not _matches(text,r'门诊|医院|hospital|clinic'):
        return _planning(text)
    if _matches(text,r'传热|过热|室温|冷库|室内温度|加热|温度阈值|room temperature|spread of heat|overheating|heat transfer'):
        return _thermal(text)
    if _matches(text,r'返修|失联|随访|寿命|尚未发生|删失|censor\w*|time to failure|follow.up|胜率|胜负|赢球|对阵|\bwinning|head.to.head|win probability|opponents?|转移概率|状态转移|maintenance regimes|transition probabilities'):
        return _timed_outcome(text)
    if 'estimate' in keys and _matches(text,r'观众票|观众投票|粉丝投票|(?:audience|fan|viewer|public) votes?'):
        return _vote()
    if keys & {'estimate','simulate','predict','optimize','compare'} and _matches(text,r'水库|库容|放水|水位|蓄水|限水|电池|放电|续航|reservoir|batter(?:y|ies)'):
        return _balance(text,keys)
    if keys & {'predict','optimize','policy','simulate','estimate'}:
        if _matches(text,r'单车|自行车|共享电动车|\bbik\w+|bicycl\w+'):
            return _shortage(keys,'借车需求','辆','一个借车站','可借的车','调入',
                '假设这段时间没有还车。第十辆借走后，后面来的人即使想借也借不到。','flow')
        if _matches(text,r'库存|缺货|补货|存货|inventory|stockouts?|restock'):
            return _shortage(keys,'订货需求','件','一家门店','现货','补进',
                '若卖完就停止接单，后面顾客的需求不会出现在销售表里。','milp')
        if _matches(text,r'门诊|挂号|医院|病人|患者|clinics?|hospitals?|patients?') and 'network' not in keys:
            return _shortage(keys,'就诊需求','人次','一个门诊时段','可预约名额','增加',
                '若约满就关闭登记，预约表看不出还有多少人想来。','queue')
    if 'spatial' in keys and _matches(text,r'相邻|邻居|空间相关|spatial autocorrelation|neighbou?r definition'):
        return _other_story(text,keys)
    if ('network' in keys or ('spatial' in keys and 'optimize' in keys)) and not _matches(text,r'神经网络|neural network'):
        return _roads(text,keys)
    if 'classify' in keys:
        return _other_story(text,keys)
    if 'simulate' in keys:
        return _balance(text,keys)
    if 'predict' in keys:
        if 'optimize' in keys and _matches(text,r'需求|供给|供应|配送|demand|supply|deliveries'):
            return _shortage(keys,'需求','份','一个供应点','可用物资','调入',
                '若物资发完就停止登记，未领到的人就不会反映在发放表里。','milp')
        return _forecast(text,keys)
    return _other_story(text,keys)

_TRANSFER={
    'predict':('先把未知的输入预测出来','选过去一个时点，遮住之后的记录，先写出当时能给的预测。再把预测值和后来观测到的真值分别送进刚才的计算，比较最终答案差了多少。','time_series'),
    'estimate':('核实计算里最难量到的数','把上面直接假定的数分成两类。能从原表读取的标明列名，其他量先用部分记录反推，再看能否解释留下的记录。','inverse'),
    'simulate':('让结果接着往后走','把这一轮结束后的状态交给下一轮，用当时的条件重新计算。逐期核对真实记录，看看偏差从哪一步开始积累。','system_dynamics'),
    'network':('核对点与点之间能否连通','把安排里涉及的地点与可走的路线逐一配对，核对方向、所需时间和容量。若有一段无法通过，重算受影响的部分。','shortest_path'),
    'spatial':('把结果放回地图','按相同空间单位画出刚才的结果，找出最偏离整体判断的地方。把一整片区域留到最后检验，避免只靠相邻记录就猜对。','spatial'),
    'optimize':('把结果变成可执行的选择','把刚算出的结果当作输入，列出可以改变的数量。先试当前安排，再试只改一项的安排，逐条剔除违反限制的方案。用同一组条件比较可行方案，检查输入变化时是否还会选它。','robust'),
    'compare':('让候选方案面对相同条件','固定刚才使用的输入，只换比较对象。列出指标改善了多少以及付出的代价，再找一个会颠倒顺序的条件。','sensitivity'),
    'policy':('把计算结果写成行动条件','先说明维持现状的后果，再用同一批输入重算采取措施后的结果。写清执行者、可能受损的人、应观察的指标和停止条件。两个情景之间的差还需独立证据才能解释为措施的实际效果。',''),
    'check':('找出结论最脆弱的地方','只改动一个最难确定的输入，保持其他条件不变，记录结果变化。若小幅变化就会翻转结论，把分界点连同推荐一起写出来。','sensitivity'),
}

def fallback(info):
    topics,duties,limits,delivery,links=_clues(info)
    keys=set(links)
    text=' '.join(_NEGATIVE.sub('',r['text']) for r in topics)
    title,hook,stages,finish=_scene(text,keys)
    # Include actual evidence once, unambiguously outside the hypothetical.
    material=next((r for r in topics if r not in duties and _MATERIAL.search(r['text'])),None)
    background=material or next((r for r in topics if r not in duties),None)
    chosen=([background] if background else [])+(duties if len(duties)<=3 else [duties[0],duties[-1]])
    bus=bool(keys) and _bus_dispatch(text)
    if bus:
        selected=next((r for r in topics if _matches(r['text'],r'备用车|备车|公交|巴士|\bbus(?:es)?\b')),None)
        chosen=[r for r in topics if r is selected or r is material]
        if not chosen:
            chosen=duties[:1]
    chosen.sort(key=lambda v:info['rows'].index(v))
    lead=hook+(('\n\n题面线索　'+'　'.join(_cite(r,120) for r in chosen)) if chosen else '')
    scope=info.get('scope',{})
    if scope.get('status')=='restricted':
        lead+=' 数据限用题目指定的范围。演练中若有原表未提供的量，只能作为假设讨论。'
    elif scope.get('status') in ('open_license','supplement'):
        lead+=' '+scope.get('note','')
    if _matches(' '.join(r['text'] for r in info['rows']),r'附件|附表|\.csv\b|\.xlsx\b|\battach\w*|provided data|supplied data'):
        lead+=' 这里仅读取题面，附件的列名、数值和完整性仍需核对。'
    elif keys and not any(_MATERIAL.search(r['text']) for r in topics):
        lead+=' 目前没有识别到明确的数据说明，先核实有哪些量能直接观测。'
    covered={k for _,ks,_,_ in stages for k in ks.split()}
    extra=[k for k in _TRANSFER if k in keys-covered]
    # Continue the same calculation for secondary requests, never splice
    # another unrelated numerical exercise into this story.
    if extra:
        k=extra[0]
        heading,body,method=_TRANSFER[k]
        stages.append((heading,k,body,method))
    parts=[]
    for heading,ks,body,method in stages:
        matched={r['id'] for k in ks.split() for r in links.get(k,())}
        refs=[r['id'] for r in duties if r['id'] in matched]
        parts.append(dict(title=heading,body=body,refs='、'.join(refs[:6]),method=method))
    def cite_new(label,rows):
        new=[r for r in rows if r not in chosen]
        if not new:
            return ''
        chosen.extend(new[:2])
        return '\n\n'+label+'　'+'　'.join(_cite(r,120) for r in new[:2])
    finish+=cite_new('回到原题，还要核实这些条件',limits)
    if len(extra)>1:
        finish+='\n\n'+' '.join(_TRANSFER[k][1] for k in extra[1:3])
    if delivery:
        finish+=cite_new('另看交付要求',delivery)
        if not bus:
            finish+=' 核对收件人、篇幅和形式，用对方能采取的行动或能理解的结论开头，再说明适用条件。'
    if len(duties)>3:
        finish+='\n\n这条主线只串起代表性问题。按查证附册逐条核对其余小问，尤其是 '+'、'.join(r['id'] for r in duties[1:-1][:6])+'。'
    return dict(title=title,lead=lead,parts=parts,route=' → '.join(p['title'] for p in parts),finish=finish,
        notice='本地快速读题。标有 R 编号的引文来自题面。以下用一个另设条件的类比算例串起思路，演示数字不来自原题，也没有读取附件计算。方法链接供备选。')

def from_model(info,extra):
    a=extra['result']
    parts=[]
    for q in a.get('tasks',[]):
        if q.get('task') and q.get('approach'):
            parts.append(dict(title=q['task'],body=q['approach']+'\n\n'+q['output'],method='',refs=q['evidence']))
    if not parts:return None
    return dict(title='这道题究竟要解决什么？',lead=a['goal'],route=' → '.join(i['title'][:25] for i in parts),parts=parts,
        finish=a['blind_spot']+'\n\n'+a['check'],notice='由本地生成模型解读，须按原文核实。'+('题面较长，仅使用部分内容。' if extra.get('truncated') else ''))
