"""Read bounded bearing-intersection questions using only the supplied evidence.

This is a reading aid for a mathematical contest. It neither opens a simulator
nor treats examples in a manual as measurements from a run.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata


def _norm(text):
    s = unicodedata.normalize('NFKC', str(text)).lower()
    return re.sub(r'\s+', '', s).translate(str.maketrans('−–—〜～∘º', '---~~°°'))


def _has(s, pattern):
    return bool(re.search(pattern, s, re.I))


def _refs(rows, ids):
    """Compact consecutive row IDs, without inventing IDs in gaps."""
    ordered = sorted({int(n[1:]) for n in ids if re.fullmatch(r'R\d+', n or '')})
    known = {row['id'] for row in rows}
    groups = []
    for i in ordered:
        if known and f'R{i}' not in known:
            continue
        if groups and groups[-1][-1] + 1 == i:
            groups[-1].append(i)
        else:
            groups.append([i])
    return '、'.join(f'R{g[0]}' + (f'–R{g[-1]}' if len(g) > 1 else '') for g in groups)


def _role(text):
    if _has(text, r'第二个?(?:检测|观测|测量|监测|测向|测|采样|站)|第二站|下一(?:站|个点)|second(?:observation|site|point|station|detector|measurement)|nextmeasurement'):
        return 'second'
    if _has(text, r'直径|最小(?:外接|包围|覆盖)圆|交会定位法|diameter|enclosingcircle'):
        return 'geometry'
    if _has(text, r'模拟器|演练|正式测试|虚拟|simulator|testruns?|formaltests?'):
        if _has(text, r'(?<!全)定向|混合|directionalsource|bothomni|mixed'):
            return 'mixed'
        if _has(text, r'全向|omnidirectional'):
            return 'omni'
    return None


_N = r'(\d+(?:\.\d+)?)'
_D = r'(?:°|度|deg(?:rees?)?)'
_M = r'(?:米|m(?:eters?)?)'
_BETWEEN = r'(?:至|到|~|,|和|与|-|to|and)'
# Match a parameter in its own context. In particular, detection time and
# observation radius must not be inferred from an example's elapsed seconds.
_RULES = {
    '角误差': [
        r'\[-' + _N + _D + r'?,\+?' + _N + _D + r'\]',
        r'(?:误差|示向度|方位角|角度|error|bearing)[^。;]{0,35}?±' + _N + _D,
        r'(?:测向|角度|示向度|方位角|方向)?误差(?:绝对值)?(?:至多|最大为|不大于|不超过|上限为|在)' + _N + _D,
    ],
    '圆域半径': [r'半径(?:为|是|等于|:)?' + _N + _M + r'的?圆(?:形|域|盘)'],
    '接收距离': [
        r'(?:有效接收半径|有效接收距离|最大可被有效接收距离|接收半径|该距离)(?:\)|:)?(?:取值范围)?(?:为|在|介于|是)?\[?'
        + _N + _M + '?' + _BETWEEN + _N + _M
    ],
    '近距阈值': [r'(?:近距离阈值为|(?:与干扰源的)?距离不超过)' + _N + _M + r'(?=。|并且位于|且位于|且在|并位于)'],
    '判定半径': [r'(?:清除半径为|距离干扰源不超过|清除位置与目标干扰源距离小于等于)' + _N + _M + r'(?=[。时方])'],
    '定向半角': [r'定向方向\)?两侧各' + _N + _D],
    '速度': [r'(?:移动|行进)?速度(?:为|是|:)' + _N + r'(?:米/秒|m/s|米每秒)'],
    '切换用时': [r'切换(?:频道)?(?:时间|耗时)(?:为|是|:)' + _N + '秒'],
    '检测用时': [r'(?:检测(?:动作)?耗时(?:均)?|稳定读数(?:\(或确认无信号\))?的时间|检测时间)(?:为|是|:)' + _N + '秒'],
    '精定位用时': [r'(?:精确定位的时间|精确定位耗时)(?:为|是|:)' + _N + '秒'],
    '成功追加用时': [r'清除(?:干扰源)?所需的时间(?:为|是|:)' + _N + '秒'],
    '频道数': [r'(?:常见的|共有|共|分为)' + _N + '个频道', r'(?:编号为|channel必须是)1(?:至|到|-)' + _N],
    '个数范围': [r'(?:总数|总数量)(?:仍)?(?:在|为)' + _N + _BETWEEN + _N + '个?之间'],
    '窗口': [_N + '分钟测试窗口'],
    '运行上限': [r'(?:程序运行时间最长|开始计算最长)' + _N + '分钟'],
    '虚拟上限': [r'(?:虚拟世界中的活动时长上限为|设定上限为)' + _N + '小时'],
}


class _Evidence:
    def __init__(self, rows, questions, profiles):
        self.rows = rows
        self.row_text = {r['id']: _norm(r.get('text', '')) for r in rows}
        self.text = '。'.join(self.row_text.values()) + '。' + '。'.join(_norm(q['text']) for q in questions)
        self.files = []
        self.manuals = []
        self.data = []
        self.warnings = []
        docs = []
        for p in profiles or ():
            name = str(p.get('name', ''))
            doc = _norm('。'.join(str(v) for v in p.get('passages', [])) + '。'
                        + str(p.get('summary', '')) + '。'
                        + json.dumps([p.get(key, []) for key in ('fields', 'endpoints', 'tables')],
                                     ensure_ascii=False, default=str))
            manual = _has(doc, r'模拟器(?:使用说明|通信|操作指南)|通信(?:协议|接口说明)|指令说明|计时规则|编程指南|动作与通信指令|请求示例|指令序列')
            if not manual and _has(doc, 'measure_result|svd_deg|no_signal'):
                manual = _has(doc, r'字段|说明|取值|接口|定义|指令|手册|是否推进虚拟时钟')
            if manual:
                docs.append(doc)
                self.manuals.append(name)
                self.files.append(name)
            elif any(_observation_table(t) for t in p.get('tables', ())):
                self.data.append(name)
                self.files.append(name)
            if p.get('warnings') and name in self.files:
                self.warnings.append(name)
        self.docs = '。'.join(docs)
        self.all = self.text + '。' + self.docs
        self.params = {}
        self.conflicts = []
        for field, patterns in _RULES.items():
            values = set()
            for pattern in patterns:
                for m in re.finditer(pattern, self.all):
                    vals = tuple(float(n) for n in m.groups())
                    if field == '角误差' and len(vals) == 2 and vals[0] == vals[1]:
                        vals = vals[:1]
                    values.add(vals[0] if len(vals) == 1 else vals)
            if len(values) > 1 or (field == '角误差' and any(isinstance(v, tuple) for v in values)):
                self.conflicts.append(field)
            elif values:
                value = next(iter(values))
                nums = value if isinstance(value, tuple) else (value,)
                if all(math.isfinite(n) and 0 < n < 1e9 for n in nums) and (len(nums) == 1 or nums[0] <= nums[1]):
                    self.params[field] = value
                else:
                    self.conflicts.append(field)

    def get(self, key):
        return self.params.get(key)

    def refs(self, question, pattern):
        related = [i for i, t in self.row_text.items() if _has(t, pattern)]
        return _refs(self.rows, list(question.get('ids', ())) + related)

    def overview(self):
        text = ('一条方向读数只说明目标在某个方向附近。沿着这个方向走一段或很远，读数都可能一样。'
                '所以纸上先要回答一个更实在的问题，哪些位置还说得通，下一条信息又能排除哪些位置？')
        if self.manuals:
            text += '\n\n' + '、'.join(self.manuals) + ' 提供规则或协议说明。字段定义、请求示例和计时表都不能当成某局的实测记录。'
        elif _has(self.text, '模拟器|附件|协议'):
            text += '\n\n题面里的附录可以核对规则。本次未读到可核实的附件说明，协议字段和示例耗时需以原件为准。'
        if self.data:
            text += ' ' + '、'.join(self.data) + ' 中识别到坐标和角度列。先核对单位、同一对象的标识及记录来源，这里尚未拿这些行计算。'
        else:
            text += ' 本次未确认独立的逐点观测表。'
        if self.conflicts:
            text += ' 材料中下列参数存在不一致或不能按同一口径使用的表述，需核对原件后再代数值计算。' + '、'.join(self.conflicts) + '。'
        if self.warnings:
            text += ' ' + '、'.join(self.warnings) + ' 有读取提示，缺失的公式或表格请对照原文。'
        return text


def _observation_table(table):
    names = [_norm(c.get('name', '')) for c in table.get('columns', ()) if isinstance(c, dict)]
    return (any(re.fullmatch(r'(?:position\.)?x|横坐标|x坐标', n) for n in names)
            and any(re.fullmatch(r'(?:position\.)?y|纵坐标|y坐标', n) for n in names)
            and any(_has(n, r'示向度|方位角|bearing|svd_deg') for n in names))


def _geometry(ev):
    err = ev.get('角误差')
    text = '把每个观测点想成一束光的顶点。'
    if _has(ev.all, '逆时针') and _has(ev.all, '正东|x轴正向'):
        text += '按题面从正东逆时针量角。'
    if err and err < 90:
        text += f'每条示向度向两侧各让出 {err:g}°。'
    else:
        text += '先核实单侧角误差上限 δ。下述窄角交会假设 0° < δ < 90°，没有核实的数值不代入。'
    if _has(ev.text, '重复检测不会改变|同一地点.{0,30}固定|固定偏差'):
        text += '在同一点反复读数，固定偏差不会被平均掉。'
    text += ('每束光的两条边都向前延伸，留下两边之间的部分。用这个办法就算跨过 0° 也不会把一条窄缝画成一整圈。'
             '\n\n实际计算时，每条边界给出一个半平面。把所有不平行边界两两求交，只保留落在全部半平面里的点，合并重合点。'
             '先查交集是否为空或向无穷远敞开。前者要查读数和误差，后者没有有限直径。若交集有界且非空，逐对算顶点距离，最大值就是直径 D。'
             '这是因为固定一端，另一端在边上移动，最远距离总能在某个端点取得。退化成线段就取两端，单点直径为零。'
             '若另用圆形范围裁剪，还要处理圆弧，不能只留直线交点。')
    if err == 1:
        text += ('\n\n能否用直径 D 的圆盖住它？做一个能由这些误差带真正拼出来的反例。画边长 36 米的等边三角形，沿三条边逆时针绕一圈。'
                 '在每条边起点向后延长 900 米处取观测点，让这条边成为光束的一侧，读数朝三角形内偏 1°。'
                 '第三个顶点偏离这条边的角度为 arctan(18√3 / 918)，约 1.945°，小于整束的 2°。'
                 '所以每束都包含整个三角形，三条贴边的限制又恰好围出它。直径 36 米的圆想同时含一条边的两个端点，圆心只能在边中点，离第三个顶点约 31.18 米，超过半径 18 米。'
                 '最小覆盖圆要以三角形中心为圆心，半径 36/√3，约 20.78 米。')
        if ev.get('判定半径') == 20:
            text += '这也说明直径不到 40 米，仍不能保证一次覆盖 20 米半径内的所有候选位置。'
    else:
        text += ('\n\n直径 D 的圆不保证盖得住。以边长 a 的等边三角形为例，D 等于 a。要盖住一条边的两个端点，圆心只能在边中点，'
                 '离第三顶点却有 √3a/2，超过 a/2。这个反例也能用三束窄角构造。每束沿一条有向边从起点后方照来，只要边长相对后退距离足够小，另一侧边界就越过第三个顶点。'
                 '三束合起来正好围住三角形。')
    return ('为什么量出了直径，还盖不住整块区域？', text, 'nonlinear',
            r'示向度.{0,16}(?:方位角|误差)|逆时针|重复检测|固定偏差|误差在|误差范围|交会定位|相邻两条虚线|不超过20米')


def _second(ev):
    err, bounds = ev.get('角误差'), ev.get('接收距离')
    text = ('第一站给的是一条有宽度的方向带，沿着中线走仍可能分不清远近。把第一站暂作局部原点，把读数方向转成水平向右。'
            '先将角度带与题给范围相交，得到所有可能位置 U。第二站还没选，不能偷用真实距离来画一个“最佳点”。')
    known = err == 1 and bounds == (1000, 1500) and ev.get('近距阈值') == 5
    if known:
        text += ('\n\n从题面上、下限推一块保守的候选区域。U 内横坐标在 0 到 1500 米，纵坐标绝对值至多 1500 sin 1°，约 26.18 米。'
                 '试取第二站横坐标 710 到 790 米、纵坐标绝对值 500 到 570 米，分居中线两侧。'
                 '它到任一候选位置的距离不小于 500 减去 26.18，约 474 米，远离 5 米近距阈值。上界为 √(790² + (570 + 1500 sin 1°)²)，约 989.72 米，'
                 '低于最小接收半径 1000 米。因而在全向情形下，这两块都能再得到方向读数。')
        text += ('\n\n再比较两种同样走 900 米的选择。假设目标恰在 (720, 0)，两次偏差恰为零。去 (900, 0) 回望，'
                 '从 (10, 0) 到 (890, 0) 整段都符合两次方向。去 (720, 540) 向下看，两束近乎正交。'
                 '记 t = tan 1°，两束分别要求 |y| ≤ xt 和 |x − 720| ≤ (540 − y)t。'
                 '把前一个上界代入后一个，再代回去，得到横向偏差小于 9.65 米、纵向偏差小于 12.74 米。'
                 '这个假设例子说明侧看为什么有用，实际位置仍然未知。')
    else:
        text += ('\n\n设能确认的最小接收半径为 r，过近时没有方向值的距离为 b。'
                 '先画出离 U 内每一点都不超过 r、又离每一点都超过 b 的区域。也就是把各候选位置周围的 r 圆盘取交，再扣掉 b 圆盘的并。'
                 '若缺少明确的半径或角误差，先交出这个集合表达式，不能直接填进具体坐标。若集合为空，只能讨论可能收不到第二次读数时的备选办法。')
    text += ('\n\n在候选图上再比较走动代价与交会效果。对每个备选站，改变 U 内的假设位置及允许的角误差，按前面的交会算法算新区域直径，优先保留最坏直径较小、又不用走太远的点。'
             '有限网格只能给出抽样比较。最后把图旋转、平移回题目坐标，标出边界、可达条件和备选点，说明这是一组可行选择。')
    return ('第二次站到哪里，才看得清远近？', text, 'robust',
            r'圆形区域|逆时针|误差在|误差范围|有效接收半径|距离不超过.{1,4}米且|全向干扰源无')


def _feedback(ev, mixed):
    docs = ev.docs
    text = []
    if all(k in docs for k in ('measure_result', 'svd_deg', 'direction', 'near', 'no_signal')):
        if mixed:
            text.append('在附件的 measure_result 中，no_signal 还可能表示站在覆盖角之外。near 表示过近，没有角度。只有 direction 才有 svd_deg。')
        else:
            text.append('按附件，measure_result 只有为 direction 时才读 svd_deg。near 是太近，不能补一个 0°。no_signal 只说明这里没收到，可能在有效距离以外。')
    if not mixed:
        if all(k in docs for k in ('accepted', 'virtual_time_s', 'accepted=false')):
            text.append('只用已接受记录的 virtual_time_s 核对虚拟时间，accepted 为假时的返回值不能当作时钟归零。')
        if all(k in docs for k in ('clear_result', 'no_target_in_range', 'success')):
            text.append('按 clear_result 中的 success 计入完成数，no_target_in_range 不计。')
    return ''.join(text)


def _grid(ev, mixed):
    radius, bounds = ev.get('圆域半径'), ev.get('接收距离')
    if not bounds or not radius:
        return ('要说明有没有漏掉位置，先核实目标区域边界和接收距离的保证下限。'
                '两者未读全时，不能直接填写网格间距、检测次数或宣称覆盖整片区域。')
    if mixed and not (_has(ev.all, r'含边界|含\)|包含边界|闭半平面') and ev.get('定向半角') == 90):
        return ('先核实定向覆盖的半角和边界是否算在内。只有覆盖至少一个闭半平面时，才可直接使用“方格顶点中至少有一个落在覆盖侧”的证明。'
                '角度更窄时要对每种允许的朝向重新验证，不能沿用全向覆盖结论。')
    reach = bounds[0]
    n = max(1, math.ceil(radius * math.sqrt(2) * (2 if mixed else 1) / reach))
    side = 2 * radius / n
    distance = side * math.sqrt(2) / (1 if mixed else 2)
    if mixed:
        area = (f'仍用半径 {radius:g} 米圆域的外接正方形，把每边等分成 {n} 段。'
                f'每格边长约 {side:g} 米，对角线约 {distance:.2f} 米，不超过 {reach:g} 米。'
                '在纸上同时考察每格四个角。若隐藏点在格内，穿过它的任一直线都不可能把四个角全推到严格背面，否则整格也会在背面。'
                '所以必有至少一个角落在包含边界的正面半平面内，而且距离足够。'
                '这就为未知朝向提供了一种保守的发现保证。要覆盖圆周也得保留外侧角点。')
        if _has(ev.docs, r'可以超出目标区域|可以向模拟器提交目标区域外|允许.{0,8}目标区域外'):
            area += '附件允许观测位置超出目标区域，这条规则对证明很重要。'
        else:
            area += '该证明以允许在目标区域外观测为前提，本次未从附件确认这一点，不能直接宣称可执行。'
    else:
        area = (f'先证明“有没有漏”的一条基线。给半径 {radius:g} 米的圆域画外接正方形，每边等分成 {n} 段，'
                f'每格边长约 {side:g} 米。格内任一点到格心最远约 {distance:.2f} 米，'
                f'不超过接收半径下限 {reach:g} 米。只要每个格心都检查仍未判明的频道，全向情形下每个存在的对象至少会留下方向或过近的反馈。')
        if (radius - side / 2) * math.sqrt(2) > radius:
            area += '若格心在目标圆外且观测受限，可将其沿半径投影到圆周，对圆内任一点的距离都不会增加。'
    return area


def _time(ev):
    speed, change, measure, optical, success = [ev.get(k) for k in ('速度','切换用时','检测用时','精定位用时','成功追加用时')]
    def factor(n, action):
        return f'{n:g} × {action}' if n else f'{action} × 对应单次用时'
    terms = [f'总路程 ÷ {speed:g}' if speed else '总路程 ÷ 移动速度',
             factor(change, '换频次数'), factor(measure, '检测次数'),
             factor(optical, '精定位尝试数'), factor(success, '成功数')]
    text = '虚拟用时按秒分账，' + ' + '.join(terms) + '。'
    if _has(ev.docs, r'不会切换测向机|不切换测向机|不会改变测向机|不会触发测向机'):
        text += '按附件，精定位时指定的频道不改变当前检测频道。'
    # Use the manual's four row totals only if they were actually retained.
    demo = ('/measure' in ev.docs and '/clear' in ev.docs and
            all(_has(ev.docs, x) for x in [r'105\|105', r'6\|111', r'83\|194', r'5\|199']))
    if demo and (speed,change,measure,optical,success) == (5,1,5,3,2):
        text += ('附件的计时示例中，先走 500 米并检测，用 100 + 5 秒。原地换频再测用 6 秒。'
                 '接着走 400 米但未发现，用 80 + 3 秒。最后仍在原检测频道，原地再测只用 5 秒。'
                 '合计 105 + 6 + 83 + 5 = 199 秒。这是核对规则的算例，不是某次测试成绩。')
    elif all([measure,change,ev.get('频道数')]) and _has(ev.text, r'初始频道为1'):
        n = ev.get('频道数')
        text += (f'例如原地从当前频道开始，每个频道检测一次，用时 {n:g} × {measure:g} + '
                 f'{n-1:g} × {change:g} = {n*measure+(n-1)*change:g} 秒。这只是一轮计时代数核对。')
    else:
        text += '缺少或有冲突的单次用时先保留变量。'
    return text


def _tests(ev, q, mixed):
    text = _norm(q['text'])
    out = ''
    if _has(ev.text, r'演练|练习测试'):
        if mixed:
            out += '演练时把全向和混合两版放在相同的计时口径下，先比较漏掉多少，再比较用时，单列静默反馈造成的误判。'
        elif _has(ev.text, '比例|平均定位清除时间'):
            out += ('演练结束后，用成功个数除以总数得完成比例，用全部虚拟耗时除以成功个数得平均定位清除时间。'
                    '成功数为零时平均值无定义，失败的尝试所花的时间也不能删。')
        else:
            out += '演练用于查漏和比较代价，保留分母和每种操作的计数。'
    if '正式测试' in text:
        times = re.search(r'([一二三四五六七八九十\d]+)次正式测试', text)
        count = times[1] + '次' if times else ''
        out += f'本问的{count}正式测试逐次单列'
        if _has(ev.text, r'案例编码.{0,15}清除.{0,30}程序运行时间'):
            out += '案例编码、清除个数、平均定位清除时间和程序运行时间'
        out += '。'
        if _has(ev.all, r'无法直接读取|不显示这些案例真值|不.{0,6}直接返回'):
            out += '未知总数时不能倒填完成比例。'
        if '日志' in text:
            out += '逐次导出的日志按原件放进支撑材料'
            if '不要修改文件名' in ev.text:
                out += '，保留文件名'
            out += '。'
    return out


def _practice(ev, q, mixed):
    if mixed:
        intro = ('全向时，足够近却没收到信号，可以排除一块地方。混合后，同一个隐藏点面向一侧时，背面的观测点即使很近也可能一无所获。'
                 '把一条静默记录直接当成“这里没有”就会漏掉它。' + _feedback(ev, True))
        body = [intro, _grid(ev, True)]
        result = ('把先前只记位置的草图改成同时记位置和可能的朝向。收到方向时仍可做角度交会，没收到时只删掉按距离和朝向都必定能收到的组合。'
                  '格点方案只是用于查漏的参照，缩减点数前先拿边界位置和最不利朝向反查。')
        if _has(ev.all, r'与.{0,15}(?:有效覆盖角度范围|朝向)无关'):
            result += '题中最后一步的成功判定只看距离，切勿把方向限制再用一次。'
        body.append(result)
        heading = '静默可能来自背面，还能证明没有遗漏吗？'
        method = 'robust'
        pattern = r'定向方向两侧|有效覆盖角度|与.{0,9}朝向无关|演练测试|正式测试|接收半径|圆形区域'
    else:
        start = '把一张交会图扩展成每个频道各自的一页。'
        if ev.get('个数范围'):
            lo, hi = ev.get('个数范围')
            start += f'已知总数在 {lo:g} 到 {hi:g} 之间，只找到 {lo:g} 个时无法断言完成。'
        if _has(ev.text, r'原点出发|初始位置为\(0,0\)') and _has(ev.text, r'初始频道为1'):
            start += '从原点、频道 1 开始，分清尚未判明、已有观测和已确认完成。'
        start += _feedback(ev, False)
        body = [start, _grid(ev, False)]
        result = ('发现和完成要分别证明。把每个频道的有效读数放进交会图，检查最小覆盖圆。')
        if ev.get('判定半径'):
            result += f'当它的半径不超过 {ev.get("判定半径"):g} 米时，圆心才能按这个判据一次覆盖。'
        result += ('否则继续缩小范围，或把剩余区域分成若干能分别覆盖的小块，记下哪些已核实。'
                   '在覆盖保证不变的前提下，比较少走路和少换频道两种排序。演练要先查未完成的频道，再比较耗时。')
        body += [result, _time(ev)]
        heading = '不知道总数，什么时候才算找齐？'
        method = 'simulation_optimization'
        pattern = r'圆形区域|频道互不相同|常见的.{1,4}个频道|有效接收半径|切换时间|稳定读数|移动速度|精确定位的时间|不超过.{1,4}米|测试窗口|程序运行时间最长|虚拟世界.{0,30}上限|正式测试.{0,20}日志'
    delivery = _tests(ev, q, mixed)
    if delivery:
        body.append(delivery)
    return heading, '\n\n'.join(body), method, pattern


def explain(info, split, profiles):
    """Return a complete per-question guide, or let the general reader take over."""
    rows = info.get('rows', ())
    questions = split.get('questions', ())
    if not questions or any(not q.get('text') for q in questions):
        return None
    roles = [_role(_norm(q['text'])) for q in questions]
    if None in roles:
        return None
    ev = _Evidence(rows, questions, profiles)
    if not (_has(ev.text, r'示向度|方位角|测向|bearing|方向角')
            and _has(ev.text, r'交会|检测点|观测点|测站|测量点|triangulat|observationpoint|bearingintersection')
            and _has(ev.text, r'误差|偏差|±|errorbound|boundederror|uncertaint')):
        return None
    children = []
    for q, role in zip(questions, roles):
        if role == 'geometry':
            detail = _geometry(ev)
        elif role == 'second':
            detail = _second(ev)
        else:
            detail = _practice(ev, q, role == 'mixed')
        heading, content, method, nearby = detail
        part = dict(title=f"{q.get('label','')} {heading}".strip(), body=content, method=method, refs=ev.refs(q, nearby))
        files = ev.files if role in ('mixed', 'omni') else ev.data
        if files:
            part['files'] = list(dict.fromkeys(files))
        children.append(part)
    plan = {'geometry':'画出方向交集','second':'比较第二站','omni':'证明全向覆盖并核时','mixed':'检验未知朝向'}
    finish = ('论文里把观测点、误差边界和仍然可能的位置画在一张图上。标清哪些判断对范围内每一点都成立，哪些只在演示位置或有限网格上检查过。')
    if {'omni', 'mixed'} & set(roles):
        finish += '\n\n把虚拟时间和程序运行时间分开。'
        if ev.get('窗口') and ev.get('运行上限'):
            finish += (f'若测试窗口为 {ev.get("窗口"):g} 分钟、进入后程序上限为 {ev.get("运行上限"):g} 分钟，两者先到者为准。')
        if 'remaining_real_duration_s' in ev.docs:
            finish += '附件的 remaining_real_duration_s 表示实际剩余的现实秒数。'
        if ev.get('虚拟上限'):
            finish += f'虚拟时钟另有 {ev.get("虚拟上限"):g} 小时的上限。'
        if '中止' in ev.text and '占用一次' in ev.text:
            finish += '正式测试中止仍占一次机会。'
        finish += '没有实际结果就保留待填项，不从手册示例推算成绩。'
    return dict(title='只给大致方向，怎样判断还有哪些位置说得通？', lead=ev.overview(),
                route=' → '.join(plan[k] for k in roles), parts=children, finish=finish,
                notice='本地专题导读。几何构造和条件试算用于检验推理，不代表实测记录。未连接模拟器，未执行演练或正式测试。')

