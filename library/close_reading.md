# 美赛获奖论文精读 · A–F 各两篇

**先带着草稿来读。** 从自己的摘要、结果或建议里圈出一句最想让评委相信的话。找到下表对应的两篇论文，直接翻到指定图表，检查自己的句子需要补什么证据。

| 草稿里碰到的问题 | 两篇对读 | 带回草稿的成果 |
| --- | --- | --- |
| 假设很多，结论却只有一种 | [A1 楼梯磨损](#case-a1) · [A2 自行车配速](#case-a2) | 两种竞争解释或一组执行偏差实验 |
| 有最优解，难以说服决策者 | [B1 潜航器搜救](#case-b1) · [B2 旅游政策](#case-b2) | 备选方案、目标、窗口和切换条件 |
| 摘要称模型稳健，正文缺验证 | [C1 奥运奖牌](#case-c1) · [C2 观众投票](#case-c2) | 一句带数字和边界的结论、一张验证表 |
| 一张网络图串起太多推断 | [D1 音乐影响](#case-d1) · [D2 球队经营](#case-d2) | 一个可手算的例子、一项对照 |
| 情景和图表很多，单位难统一 | [E1 农业食物网](#case-e1) · [E2 氮循环](#case-e2) | 一张可复核的图、一份物质收支表 |
| 备忘录像摘要，执行对象不清 | [F1 野生动物贸易](#case-f1) · [F2 隐私定价](#case-f2) | 一条指定责任人、指标和复评条件的建议 |

## 如何使用这些页码

- 12 篇来自团队公开仓库，每篇的可见队号均已与 COMAP 赛果核对。含 4 篇 Outstanding Winner、7 篇 Finalist、1 篇 Meritorious Winner。样本受公开全文可得性限制，不能据此推断获奖概率或评委偏好。
- 下列页码按 **PDF 文件第一页为 1** 计，部分页眉会晚一到数页。点页码可打开本地阅读副本。没有缓存时请用同条目的团队原文链接。官方赛果用于核对奖项，团队仓库提供的版本可能与提交稿存在差异。
- “证据定位”描述论文报告的内容和数值。“审读边界”“动手改稿”和英文示范是本导学的分析与建议。模拟数值仅在论文设定下成立。英文句子均为新写，涉及拟议步骤时，先完成实验再如实改写。不要把练习中的假设写成已经完成的工作。
- 不沿用往届的封面、交付顺序、页数和 AI 使用说明。每次练习先看目标年份的题目与规则。检索其他队伍可用[离线论文目录](index.html)，数据接口见[精读卡 JSON](close_reading.json)和[论文目录数据](catalog.json)。

## A 类 · 物理机制和执行误差

一篇从可见的磨损反推不可见的人流，另一篇从已知的配速计划向前推演执行偏差。画出自己模型的箭头，在每一端标记“可测”“未知”或“决策可控”，再决定该做反演验证还是扰动实验。

<a id="case-a1"></a>

### A1　楼梯磨损的双峰能识别并排行走吗？

**2025 A · 队号 2524491 · Finalist**  
Knowledge’s Power: Unveiling the Imprints of History through Staircase Relics

[第 14 页](output/pdf/2025-A-2524491.pdf#page=14) · [第 23 页](output/pdf/2025-A-2524491.pdf#page=23) · [第 25 页](output/pdf/2025-A-2524491.pdf#page=25)　｜　[团队原文](https://github.com/hy-0003/2025MCM-A-Finalist/blob/f8c1ead65678799858871336329ca61d95e48127/2524491.pdf) · [仓库](https://github.com/hy-0003/2025MCM-A-Finalist) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_MCM_Problem_A_Results.pdf#page=9)

**值得借鉴**　把“有几个人并排走”转成可检验的假设。先画出不同走法预期留下的横向磨损分布，再说明如何从观测结果反推候选走法。这样读者可以看出判断依赖哪些物理假设。

**证据定位**　第 14 页图 4 和 §4.3.3 并排展示三种落脚点概率密度，用同一磨损量 W(x,y) 连接落脚概率与实测表面。第 23 页图 10 展示体积和相对电阻率对估算值的影响。第 25 页 §6.3 点出线性叠加、落脚分布和材料测量的限制。

**审读边界**　图 4 画的是假定走法生成的分布。行人单列通过，分时走左右两条路径也可能留下双峰。图 10 检查了参数变化，却无法排除这个竞争解释。避免把相似曲线直接写成唯一历史事实。

**动手改稿**　模拟“同时并行”和“分时分道”两组人流，固定总步数及左右边际分布。把两种预测叠在测量误差带上，检查横向深度是否足以识别同时性。

**英文示范**　Two wear peaks are consistent with side-by-side traffic, but alternating use of two lanes could produce a similar profile.

> **自查**　假如两种走法留下相同的磨损剖面，我们还能测量什么来区分它们？缺这项测量时，摘要应该把判断收窄到哪一步？

<a id="case-a2"></a>

### A2　车手执行不了最优计划时，会损失多少时间？

**2022 A · 队号 2211470 · Finalist**  
How to Win Before Start

[第 14 页](output/pdf/2022-A-2211470.pdf#page=14) · [第 17 页](output/pdf/2022-A-2211470.pdf#page=17) · [第 18 页](output/pdf/2022-A-2211470.pdf#page=18) · [第 19 页](output/pdf/2022-A-2211470.pdf#page=19) · [第 23 页](output/pdf/2022-A-2211470.pdf#page=23)　｜　[团队原文](https://github.com/zhenxuhuang/MCM-ICM-2022/blob/b0a67a27741520bb41a97c5aabbeaadbf9710a51/%E6%95%B0%E6%A8%A1%E7%BE%8E%E8%B5%9BF%E5%A5%96%E8%AE%BA%E6%96%872211470.pdf) · [仓库](https://github.com/zhenxuhuang/MCM-ICM-2022) · [COMAP 赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2022/results/2022_MCM_Problem_A_results.pdf#page=8)

**值得借鉴**　在最优功率曲线之外，再评估人能否执行计划。把环境变化和操作误差分开施加，统一用相对完赛时间变化回答教练最关心的问题。

**证据定位**　第 14 页图 4–6 从东京赛道条件推进到配速结果，第 17 页图 14 换成自设赛道。第 18–19 页图 15–16 分别改变风速与风向。第 19 页式 16–17 和图 17 汇总分段能量扰动，横轴偏差相同时，东京赛道的时间损失曲线更陡。第 23 页开始写给车队主管的指导。

**审读边界**　汇总偏差会掩盖误差发生的位置，带正负号的误差相加还可能相互抵消。两条赛道的模拟不足以支持任意赛道都稳健的判断。给教练的容许误差应写清路段和损失范围。

**动手改稿**　固定能量预算，分别把同一份功率偏差移到上坡和平路。多次扰动后，报告完赛时间损失的中位数和第 90 百分位，用一句话指出最要守住的路段。

**英文示范**　At comparable levels of pacing error, the model predicts a larger time penalty on the Tokyo course than on the synthetic course.

> **自查**　两名车手的总能量偏差相同，一人把偏差集中在上坡，另一人集中在下坡。我的稳健性指标能分辨后果吗？

## B 类 · 如何定义“最优”

搜救方案可能因目标变化而更换投放点，旅游策略可能因评价时段变化而改选政策。并排抄下两篇的目标变量、优化方向和时间范围。回到草稿，把“最优方案”改成带条件的完整句子。

<a id="case-b1"></a>

### B1　潜航器搜救中，怎样定义最优投放点？

**2024 B · 队号 2404311 · Finalist**  
Submersible Prediction and Search in the Ionian Sea

[第 16 页](output/pdf/2024-B-2404311.pdf#page=16) · [第 17 页](output/pdf/2024-B-2404311.pdf#page=17) · [第 20 页](output/pdf/2024-B-2404311.pdf#page=20) · [第 22 页](output/pdf/2024-B-2404311.pdf#page=22)　｜　[团队原文](https://github.com/JaspinXu/mcm-2024-b-submersible-search/blob/243d10f057b9ea94f9cfa144e42b0068ed118085/paper/paper.pdf) · [仓库](https://github.com/JaspinXu/mcm-2024-b-submersible-search) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/results/2024_MCM_Problem_B_Results.pdf#page=3)

**值得借鉴**　让同一批候选位置接受两种评价，再把排名差异变成可执行的路线。先确定“找得快”和“找到的机会大”如何度量，读者才能判断建议适合哪种现场条件。

**证据定位**　第 16 页图 12 与相邻文字设定示例失联点、20 条预测路径和 59 × 59 的候选网格。第 17 页图 13 分别按概率峰值和到峰时间挑选投放点，两张曲面的优选区域形状不同。图 14 把起点接到搜索轨迹。第 20 页图 18 扰动水流与密度，第 22 页转入政府备忘录。

**审读边界**　概率最快达到峰值的方案也可能只有一个很低的峰。到峰用时与首次发现的期望用时含义不同。示例海况和坐标也限制了可迁移性，给决策者的建议需要写明期限及未发现的风险。

**动手改稿**　给两个候选点补一张小表，列出固定时限内的发现概率、成功样本的中位发现时间和未发现比例。先讲选择标准，再把一条路线写入备忘录。

**英文示范**　With a fixed search deadline, we would rank launch sites by the probability of detection before that deadline.

> **自查**　如果一个方案只需 10 分钟便达到很低的成功概率峰值，另一个要 20 分钟但成功率更高，我的目标函数会选谁？这符合委托方的时限吗？

<a id="case-b2"></a>

### B2　旅游政策的第一名能领先多久？

**2025 B · 队号 2524607 · Finalist**  
Building a Balanced Future: Sustainable Tourism Development in Juneau’s Wilderness

[第 9 页](output/pdf/2025-B-2524607.pdf#page=9) · [第 13 页](output/pdf/2025-B-2524607.pdf#page=13) · [第 14 页](output/pdf/2025-B-2524607.pdf#page=14) · [第 23 页](output/pdf/2025-B-2524607.pdf#page=23)　｜　[团队原文](https://github.com/Heath000/COMAP-2025-B-Fanalist/blob/9e4c10d4e487fa88f11e730a87ee674323c20af5/2524607.pdf) · [仓库](https://github.com/Heath000/COMAP-2025-B-Fanalist) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_MCM_Problem_B_Results.pdf#page=11)

**值得借鉴**　把四项政策开关组合成完整的备选集。用年度曲线找策略更替的时机，用排序表量化胜出幅度，最后给管理部门一个可复核的调整条件。

**证据定位**　第 9 页表 3 用来解读政策组合。第 13 页图 4 比较 16 种方案，正文分别推荐 2035 年以前的 1001 和此后的 1011，变化在于是否提费。表 4 前两名得分为 0.8515 和 0.8433，仅差 0.0082。第 14 页图 5 继续讨论新增支出，第 23 页的信面向朱诺旅游管理方。

**审读边界**　按时期统计的最优方案不保证每年都领先。分数接近时，需求预测、指标权重及切换成本都可能让排序改变。表 4 的标题说有六项，页面可见编号只到 5，提醒终稿复核标题、行数与正文。

**动手改稿**　把前两名的年度得分作差，画出零线、预测区间和切换成本折算后的阈值。明确连续多少年超过阈值才建议调费，并标记该阈值的来源。

**英文示范**　The leading plans differ by 0.0082 index points, so the choice warrants a check against alternative weights.

> **自查**　如果前两名排序随权重轻微变化就会交换，我仍会强推第一名吗？能否给出触发换策的可观测条件？

## C 类 · 预测和反事实的验证

奖牌论文提醒你逐对象检查预测，投票论文提醒你逐实验检查信息边界。核对摘要里的每个百分号，写清对象、时段、样本量、分母、基线，以及预测当时能获得哪些数据。

<a id="case-c1"></a>

### C1　奖牌预测的摘要，能经得起逐国核对吗？

**2025 C · 队号 2510006 · Outstanding Winner**  
2028 LA Olympics: Who Will Dominate the Medal Count?

[第 1 页](output/pdf/2025-C-2510006.pdf#page=1) · [第 20 页](output/pdf/2025-C-2510006.pdf#page=20) · [第 22 页](output/pdf/2025-C-2510006.pdf#page=22) · [第 23 页](output/pdf/2025-C-2510006.pdf#page=23)　｜　[团队原文](https://github.com/Nahuyiur/2025-MCM-ICM-Problem-C/blob/f0b6ea4a848842327f640c7e0a0fc96a5b7dd43e/papers/2025%20MCM%20Problem%20C%20paper%28Outstanding%20Winner%29.pdf) · [仓库](https://github.com/Nahuyiur/2025-MCM-ICM-Problem-C) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_MCM_Problem_C_Results.pdf#page=2)

**值得借鉴**　从摘要里选一句最强的稳定性判断，回正文找一个支持它的国家，再找一个反例。把适用对象和变化幅度写进摘要，比笼统承诺可靠更有用。

**证据定位**　第 1 页摘要谈到强队预测的稳定性。第 22 页图 22–26 调整置信水平，第 23 页表 8–9 改变相关系数 r。r 从 0.3 升至 0.7 时，美国的预测总奖牌数保持 139，中国从 96 降至 77，预测金牌数从 38 降至 31。两组图表分别回答区间设定与点预测敏感性的问题。

**审读边界**　改变名义置信水平不能证明区间在未来达到相应覆盖率。第 20 页表 6 的四个教练检验 p 值均大于 0.05，表 7 的聘任收益宜标明是预期情景。这里既缺乏因果效应的充分证据，也不能由此断言没有效应。

**动手改稿**　用更早届次训练，留出下一届验证，逐届滚动。表格并列国家、点预测绝对误差、区间宽度和是否覆盖，说明覆盖率的样本量，再重写摘要的一句结论。

**英文示范**　As r increased from 0.3 to 0.7, the projected US total stayed at 139 medals, while China’s projection fell from 96 to 77.

> **自查**　摘要里的“稳健”具体指哪个对象、哪个参数和多大的变化？有没有一个重要对象会推翻这句概括？

<a id="case-c2"></a>

### C2　隐藏投票问题中，回放、预测、改规则各能证明什么？

**2026 C · 队号 2627351 · Finalist**  
Behind the Ballroom Scores: Reconstructing Fan Voting and Designing Fairer Rules for DWTS

[第 9 页](output/pdf/2026-C-2627351.pdf#page=9) · [第 11 页](output/pdf/2026-C-2627351.pdf#page=11) · [第 20 页](output/pdf/2026-C-2627351.pdf#page=20)　｜　[团队原文](https://github.com/alectimison-maker/2026MCM-ICM_C/blob/2fcf7bb344e6fa7c295ec771b5be79c3a9ebd361/2627351_submitted_paper.pdf) · [仓库](https://github.com/alectimison-maker/2026MCM-ICM_C) · [COMAP 赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/results/2026_MCM_Problem_C_Results.pdf#page=15)

**值得借鉴**　把复现历史淘汰、预测下一周、替换规则后的反事实比较分成三项实验。各自交代允许使用的信息、入选样本和评价分母，让读者知道模型究竟通过了哪一关。

**证据定位**　第 9 页表 4 检查历史结果的一致性。第 11 页表 6 评估 213 周的提前一周预测，图 4 统一画出三条淘汰规则，图下另选出 264 个符合条件的单淘汰周。第 20 页 §7.3–7.4 按第 1–17 季和第 18–34 季切分，表 11 给出训练 134 周、测试 130 周，测试期 RescueRate 为 0.789，ChangeRate 为 0.385。

**审读边界**　前者针对原规则下出局的评委前三选手，后者统计淘汰名单变化的周数占比。两个比例的分母不同。固定当周阵容做局部比较，不能据此推断整季冠军，也不能证明还原了真实票数。作者在第 20 页解释了这项边界。

**动手改稿**　为三项实验各补一行，写出信息截止时刻、样本筛选、基线、分子和分母。遮住本周淘汰结果后重跑预测，检查是否意外用了未来信息。

**英文示范**　In the 130 held-out weeks, switching rules changed the elimination set in 38.5% of cases. The comparison holds each week’s lineup fixed.

> **自查**　我的验证表能让人逐项指出预测时已知哪些信息、每个比例除以什么、为什么不同实验的样本量不同吗？

## D 类 · 从网络指标到决策

音乐论文里的边和球队模型里的每一次转换，都需要可检验的含义。任选自己框架图中的一根箭头，写下证据、竞争解释和一个可做的对照。验证越薄弱的箭头，越值得优先补实验。

<a id="case-d1"></a>

### D1　音乐影响网络中的一条边，能用时间序列复核吗？

**2021 D · 队号 2107091 · Outstanding Winner**  
How Does Musical Influence Lead to Musical Revolution?

[第 7 页](output/pdf/2021-D-2107091.pdf#page=7) · [第 9 页](output/pdf/2021-D-2107091.pdf#page=9) · [第 17 页](output/pdf/2021-D-2107091.pdf#page=17) · [第 23 页](output/pdf/2021-D-2107091.pdf#page=23)　｜　[团队原文](https://github.com/liujiyaoFDU/2021-ICM-D-Outstanding/blob/ec839acb825e21a52c46492e8c079c6cb3b291b5/2107091.pdf) · [仓库](https://github.com/liujiyaoFDU/2021-ICM-D-Outstanding) · [COMAP 赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2021/results/2021_ICM%20Problem_D_Results.pdf#page=2)

**值得借鉴**　读完网络总图后，挑一条边追问关系在何时出现。用短期跳变与长期累积分开描述相似性，再展示同一来源下两位跟随者的差异，让抽象指标有可对照的观察对象。

**证据定位**　第 7 页图 3 画影响力的频数分布，第 9 页图 4 展示局部网络。第 17 页图 13 把两条时间线对齐，式 22–24 用相邻窗口相似度的相对变化构造短、长期得分。窗宽为 5、步长为 3。表 7 把同一影响者的两位跟随者并排放置。第 23 页讨论窗宽改变带来的影响。

**审读边界**　流派整体变化也会让两位创作者更相似。再试着手工复算一步。第 17 页表 7 首行给出 LTS = 0.00033、STS = 0.01251，按式 24 代入得到约 0.00284，而表中 IDS 为 0.000334。引用该数前需查核实现与排版。

**动手改稿**　以相同年代和流派的无边配对作对照，同时打乱时间顺序。比较原始边与对照边的得分分布，复算一行指标后才把阈值写入结论。

**英文示范**　A short-lived rise in similarity may reflect a genre-wide shift. Matched pairs without a documented link provide a useful comparison.

> **自查**　若选取同时期、同流派但无已知关联的两位创作者，我的方法会以多高的频率也判为有影响？

<a id="case-d2"></a>

### D2　球队签约的利润和估值，为什么指向不同选择？

**2026 D · 队号 2608869 · Finalist**  
From Wins to Worth: A Quantitative Model of Performance, Attendance, Revenue, and Valuation for Sports Teams

[第 10 页](output/pdf/2026-D-2608869.pdf#page=10) · [第 13 页](output/pdf/2026-D-2608869.pdf#page=13) · [第 21 页](output/pdf/2026-D-2608869.pdf#page=21) · [第 22 页](output/pdf/2026-D-2608869.pdf#page=22) · [第 23 页](output/pdf/2026-D-2608869.pdf#page=23)　｜　[团队原文](https://github.com/WeiLai-OpsFin/comap-icm-2026-d-finalist-wnba-team-valuation-model/blob/3efa32aa320bbab0569f89a5e080cee2b60b5ea2/docs/2608869.pdf) · [仓库](https://github.com/WeiLai-OpsFin/comap-icm-2026-d-finalist-wnba-team-valuation-model) · [COMAP 赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/results/2026_ICM_Problem_D_Results.pdf#page=3)

**值得借鉴**　沿着胜率、上座率、收入到球队估值逐层查证。决策表同时列出下行情景和中位结果，读者可以分别按短期利润和长期估值作判断。

**证据定位**　第 10 页图 5–6 将 Elo 轨迹和胜率校准放在一起，第 13 页图 7 比较上座表现。第 21–22 页图 10–11 检查随机风险和单因素敏感性。第 22–23 页表 4 以百万美元计，维持阵容和签约明星的模拟利润中位数分别为 6.02 和 1.03，估值中位数却分别为 293.78 和 333.80。两种目标给出相反排序。

**审读边界**　维持阵容和签约明星同时采用了 0.05 与 0.07 两种目标杠杆水平。把两列之差全部归因于签约会混入融资条件的影响。胜率校准曲线中的偏差也可能传到后续收入估计。

**动手改稿**　构造阵容选择与杠杆水平的交叉表，先在同一列比较阵容，再在同一行改变杠杆。逐格列示利润第 10 百分位和估值中位数，标出违反现金约束的格子。

**英文示范**　The signing scenario yields a higher median valuation and a lower median profit. Its leverage target also differs from the baseline.

> **自查**　我推荐的是一套阵容与融资的组合，还是某一项措施的独立作用？这两种表述各需要什么对照？

## E 类 · 同一道农业题的两种证据

两篇做的是同一届同一题。先看第一篇第 12–13 页，再看第二篇第 23 页。前者区分肥料和杀虫剂，后者区分除草剂和杀虫剂。“只使用一种”并非同一个处理条件。先统一干预定义、时间窗、产量单位，再尝试横向比较。

<a id="case-e1"></a>

### E1　一张农业敏感性热图，应该先读哪一个格子？

**2025 E · 队号 2508861 · Outstanding Winner**  
Symphony of Eco-Agriculture: A New Music of Harmonious Coexistence

[第 7 页](output/pdf/2025-E-2508861.pdf#page=7) · [第 12 页](output/pdf/2025-E-2508861.pdf#page=12) · [第 13 页](output/pdf/2025-E-2508861.pdf#page=13) · [第 22 页](output/pdf/2025-E-2508861.pdf#page=22) · [第 25 页](output/pdf/2025-E-2508861.pdf#page=25)　｜　[团队原文](https://github.com/Catcat-Lee/Outstanding-Winner-Paper-for-Problem-E-at-ICM-2025/blob/1719086125dbad806dc06472465bfdcaa7bed957/2508861.pdf) · [仓库](https://github.com/Catcat-Lee/Outstanding-Winner-Paper-for-Problem-E-at-ICM-2025) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_ICM_Problem_E_Results.pdf#page=2)

**值得借鉴**　让同一类对象在所有情景图中占据相同位置，先让人看清施肥和用药改变了谁，再追问模型对哪些参数最敏感。热图的每个单元格都应能回到一个可手算的量。

**证据定位**　第 7 页图 5 交代食物网。第 12–13 页图 9–11 对照肥料和农药均使用、停用肥料、停用杀虫剂三种情景，左侧画消费者，右侧画作物。第 22 页图 19 的行是 ±5%、±10%、±15% 和基准，列是参数组合。肥料与杀虫剂联合扰动列合计 8.28，单独扰动死亡率列合计 6.35。第 25 页转向农户。

**审读边界**　图上方的 SSC 是输出相对变化与输入相对变化的比值。基准行没有输入变化，公式在此处分母为零。图中把该行列为 1.00，需说明约定。列合计与单格 SSC 的尺度不同，不能把单格阈值直接用于总和，联合扰动还要定义方向和步长。

**动手改稿**　挑一个非基准格，从原始输入、输出和基准值重算。将基准格标成参考或留空，另外说明列汇总方法。若主张存在交互作用，加做两个单因素与联合扰动的差分比较。

**英文示范**　The baseline has zero input change, so we leave its sensitivity coefficient undefined and report the baseline output separately.

> **自查**　我的热图里每种颜色对应的量是什么？基准格、单次扰动和整列合计能否用同一个公式和阈值解释？

<a id="case-e2"></a>

### E2　同一道农业题，如何沿氮的去向检查模型？

**2025 E · 队号 2515324 · Finalist**  
From Forest to Farm: Modeling Nitrogen Dynamics for Sustainable Agriculture

[第 5 页](output/pdf/2025-E-2515324.pdf#page=5) · [第 8 页](output/pdf/2025-E-2515324.pdf#page=8) · [第 19 页](output/pdf/2025-E-2515324.pdf#page=19) · [第 23 页](output/pdf/2025-E-2515324.pdf#page=23) · [第 25 页](output/pdf/2025-E-2515324.pdf#page=25)　｜　[团队原文](https://github.com/LUKEQ420/MCM-ICM-2025-E-Nitrogen-Cycling-Model/blob/fb579acd7107706e055c8a10f921f9f56498a06a/paper/2515324.pdf) · [仓库](https://github.com/LUKEQ420/MCM-ICM-2025-E-Nitrogen-Cycling-Model) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_ICM_Problem_E_Results.pdf#page=6)

**值得借鉴**　给复杂食物网选一个能跨营养级追踪的物理量。对照符号表和流向图追一笔氮，从进入土壤到随收获移出，就能发现漏项、单位混用及内部转移的重复计数。

**证据定位**　第 5 页表 1 列符号及单位，第 8 页表 2 给出参数。第 19 页图 10 把食物网和氮循环连起来。第 23 页图 13 比较两种药剂均用、仅用杀虫剂、两者均不用时的优势物种，图 14 的中间一组柱高差异最大，对应仅用杀虫剂时收成对竞争系数更敏感。第 25 页的信将氮循环转成农户熟悉的秸秆利用与还田选择。

**审读边界**　第 23 页 §9.2 承认食物网数据不足，参数难以稳定估计。这组柱高展示模型情景差异，推广到真实农地前还需本地观测。借鉴时应核对施肥、秸秆留存与收获移出的系统边界。

**动手改稿**　任选一个收获周期，按相同面积和时间单位列出期初、外部输入、外部输出与期末氮量。将未闭合差额除以总输入并报告。给农户的信里写明先在哪块地试验、监测什么、何时复评。

**英文示范**　Under the insecticide-only scenario, simulated harvests varied most across the tested competition coefficients.

> **自查**　把所有种群、土壤和残体的氮储量加总，内部转移是否抵消？剩余的增减能否逐项对应外围的输入和输出？

## F 类 · 机构选择和政策写作

一篇从评分表进入项目备忘录，另一篇先交代政策诉求再给数值模型。各自抽出一条建议，标明谁来做、凭什么、何时停止。最后把同一条建议分别写给负责预算的人和负责执行的人。

<a id="case-f1"></a>

### F1　谁最适合牵头打击非法野生动物贸易？

**2024 F · 队号 2426291 · Meritorious Winner**  
非法野生动物贸易项目（按题意标识，公开版首页未列独立题名）

[第 5 页](output/pdf/2024-F-2426291.pdf#page=5) · [第 8 页](output/pdf/2024-F-2426291.pdf#page=8) · [第 18 页](output/pdf/2024-F-2426291.pdf#page=18) · [第 20 页](output/pdf/2024-F-2426291.pdf#page=20) · [第 21 页](output/pdf/2024-F-2426291.pdf#page=21)　｜　[团队原文](https://github.com/K-PK66/MathematicalContestNModeling2426291/blob/43c0629a7e644368271291067cd3f7d7fbe19901/2426291/Solution/2426291.pdf) · [仓库](https://github.com/K-PK66/MathematicalContestNModeling2426291) · [COMAP 赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/results/2024_ICM_Problem_F_Results.pdf#page=25)

**值得借鉴**　把选择执行机构与判断项目效果分开。前者需要透明的评分依据，后者需要明确行动、机制和可观测成效。写备忘录时让收件人能找到自己负责的环节。

**证据定位**　第 5 页表 2 列筛选因素。第 8 页表 3 展示一个候选方的五档打分表，表 4 比较五类主体，财力较强的政府为 73.95，野生动物保护组织为 70.83，相差 3.12 分。第 18 页图 10 连接多方协作，第 20 页图 11 展示调整结果，第 21 页是单页备忘录。

**审读边界**　3.12 分是筛选得分差，不能换算成非法交易下降幅度。第 20 页 §7.3 也指出测试数据不足。若没有真实访谈记录，只能如实标明演示性赋值及其依据，不能借用论文里的专家访谈叙述。

**动手改稿**　复算一行评分，把两项高权重指标分别调低一档，观察排名。另拟一句给执行方的指令，明确负责机构、五年内的阶段目标、检查指标和触发纠偏的条件。

**英文示范**　The government category leads the wildlife organizations by 3.12 points on our selection scale. Project outcomes require a separate evaluation.

> **自查**　如果执行方质疑某项权重，我能说明谁给的分、依据何在，以及怎样调整才会让前两名交换位置吗？

<a id="case-f2"></a>

### F2　隐私定价建议中的一个数字，能追溯到哪里？

**2018 F · 队号 93036 · Outstanding Winner**  
PIPE: Estimate the Value of Private Information

[第 2 页](output/pdf/2018-F-93036.pdf#page=2) · [第 3 页](output/pdf/2018-F-93036.pdf#page=3) · [第 9 页](output/pdf/2018-F-93036.pdf#page=9) · [第 19 页](output/pdf/2018-F-93036.pdf#page=19) · [第 20 页](output/pdf/2018-F-93036.pdf#page=20)　｜　[团队原文](https://github.com/ICM2018-TEAM93036/ICM2018-TEAM93036/blob/16be9b40cba2c08909fc66f3bc26c65ee4e85c92/93036.pdf) · [仓库](https://github.com/ICM2018-TEAM93036/ICM2018-TEAM93036) · [COMAP 赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2018/results/2018_ICM_Problem_F_Results.pdf#page=2)

**值得借鉴**　先读面向决策者的备忘录，再倒查支撑每句话的图表。把人群和数据用途放进同一张图，能帮助读者定位哪些情境需要差异化讨论。

**证据定位**　第 2–3 页的备忘录从决策者视角讲隐私保护，提出在服务设计阶段就考虑信任与保护。第 9 页正文图 1 展示总体模型。第 19 页表 5 为不同数据用途给出需求特征向量。第 20 页图 8 用分组柱比较六类人群在社交、金融、健康、搜索和位置五个领域的信息价值。图下正文仍可见未解析的章节引用。

**审读边界**　图 8 缺少可读的纵轴刻度和数值单位，柱高只能帮助读者比较相对大小。交易价值、泄露损害和公平补偿需要各自的定义与证据。旧赛题的备忘录位置和篇幅安排也须按当年规则重新核对。

**动手改稿**　重画一张可独立阅读的图，补上纵轴、单位、时间范围和一处数值标注。把信件中的政策建议和证据页码逐一配对，全文搜索问号占位和未解析引用。

**英文示范**　The chart supports a comparison across groups. Setting compensation would also require evidence on the harm caused by disclosure.

> **自查**　只看给决策者的一页纸，读者能说清我们估计的是哪一种价值、采用什么单位、适用于谁，以及不能推导什么吗？

## 合上论文后的十分钟

| 时间 | 直接在草稿上做的动作 | 完成标准 |
| --- | --- | --- |
| 第 1–2 分钟 | 给摘要里的关键数字标上来源图表和页码 | 换一名队友也能找到相同数字 |
| 第 3–4 分钟 | 从一张图选一个点，或从表中选一行，代入正文公式 | 单位、分母、舍入和文字表述一致 |
| 第 5–6 分钟 | 写一个可能推翻结论的情景 | 模型能复测，或已在局限中明确未验证 |
| 第 7–8 分钟 | 遮住图表旁的正文，独立读图 | 看得出对象、时段、情景、单位、基线和变化方向 |
| 第 9–10 分钟 | 让一名没写模型的队友读建议 | 能复述谁做什么、何时复评、什么结果会改变决定 |

### 留一行改稿记录

| 草稿原句 | 自己的证据页和实验编号 | 最强反例或未验证条件 | 收窄后的英文主张 | 待补实验及负责人 |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

借鉴记录只需指出学到的论证动作。若实际使用了他人的模型、数据或图表，另行核对原始来源和使用条件并在论文中标引。不得把往届团队的成绩、访谈、数据、实验结果或代码贡献写成自己的工作。

