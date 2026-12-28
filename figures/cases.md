# 近三年美赛选图手册

18 道题对应 54 个制图任务。每个建议都回到题面的一项分析需求。先判断自己有没有支撑这张图的数据或模型输出，再决定画不画。**示例链接只展示图型和风格，不含这些赛题的计算结果。**

- 点题号进入官方题面或官方题目页，早期题目页可能需要登录。可对照本地题库同编号文本。另见 [COMAP 历年目录](https://contest.comap.com/undergraduate/contests/matrix/index.html)。
- 点击图名在离线画廊预览该图型。输入映射中的英文键是绘图程序接口，等号后为字段含义。最终列名由自己的 CSV 决定。
- 每题三幅图供选择。优先保留真正改变判断的结果图、解释误差的验证图和能落到行动的决策图。数据、图注和限制应自洽。
- [输入格式及命令](guide.md) · [机器可读建议](cases.json) · [绘图技能](mcm-figures/SKILL.md)

## 2024 年

### [2024A　资源与性比](https://www.comap.org/membership/member-resources/item/resource-availability-and-sex-ratios)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [多系列折线](gallery/index.html#line/journal) | 对照固定与随资源变化的性比策略，检查七鳃鳗种群在同一资源冲击下的长期变化。 | x=时间（年），y=同一生命阶段的种群数量，group=性比策略。资源情景另分图。 | 不能把题给的两组观测比例直接当成对所有环境都成立的函数。统一初值、资源路径与计数阶段。 |
| [矩阵热图](gallery/index.html#heatmap/engineering) | 找出生态系统由恢复变为持续波动的参数区间。 | x=资源水平档，y=性比响应强度档，z=统一扰动后固定窗口内的相对偏离量。 | 仿真期有限。给出稳定判据、观测窗口和基准，不能用末时刻数值宣称渐近稳定。 |
| [双端点比较](gallery/index.html#paired/mono) | 比较两种性比策略下其他生态组分的长期表现，辨认哪些组分可能受益。 | label=种群或生态组分，a=固定性比下相对基准丰度，b=可变性比下同口径丰度。 | 不同种群需各自选用正的参照量。不要把标准化增幅大小等同于绝对数量变化。 |

### [2024B　潜航器搜寻](https://www.comap.org/membership/member-resources/item/searching-for-submersibles)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [六边形密度](gallery/index.html#hexbin/night) | 呈现失联后某一时刻潜航器位置的不确定区域，筛查水平搜索重点。 | x=局地东向位移（km），y=北向位移（km）。每行一条等权轨迹在同一时刻的位置。 | 计数图只反映水平投影。按深度层和时刻分图。权重不等时应先算网格概率并改用热图。 |
| [平面路线](gallery/index.html#route/night) | 比较不同搜索设备从部署点出发的覆盖顺序。 | x=投影东坐标（km），y=投影北坐标（km），step=访问序号，group=设备。 | 直线段只表访问次序。搜索宽度、航速、深度限制与地形可行性另行验算。 |
| [多系列折线](gallery/index.html#line/journal) | 比较随累计搜索结果更新的发现概率曲线，判断加派设备何时有价值。 | x=搜索时长（h），y=截至该时刻发现的累计概率，group=搜索方案。 | 不能只对已找到的轨迹算分位数。未找到和右删失需保留并声明估计方法。 |

### [2024C　网球比赛走势](https://www.comap.org/membership/member-resources/item/momentum-in-tennis)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [多系列折线](gallery/index.html#line/journal) | 呈现单场比赛逐分走势，判断哪一方在何时占优。 | x=整场连续得分序号，y=扣除发球优势后的有符号表现差，group=模型口径（可选）。 | 注明正值指向的球员，比赛内不能在每局重置横轴。预测线不能使用未来比分。 |
| [等宽直方图](gallery/index.html#hist/policy) | 把观察到的连胜长度与保留发球结构的随机对照放在同一参照系。 | y=每次零假设重模拟的最长连胜分数。另在图注写入实测值、模拟次数和尾部比例。 | 不可仅凭长连胜说明势头存在。对照需保留比赛长度和发球安排，先定义检验统计量。 |
| [概率校准](gallery/index.html#calibration/policy) | 检验模型预报的势头反转概率在其他比赛中是否可靠。 | prob=未来固定分数窗口内反转的预测概率，actual=窗口内是否反转（0/1）。 | 按比赛划分训练与测试。相邻窗口可能重叠，分箱样本数不能当成独立样本量。 |

### [2024D　五大湖水位调度](https://www.comap.org/membership/member-resources/item/great-lakes-water-problem)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [分支流程图](gallery/index.html#flow/engineering) | 说明五大湖及出流控制模型的依赖关系，定位两处控制决策。 | source=上游状态或当期调度量，target=下游状态或下一期状态。每行一条有向依赖。 | 存在回流时用时间展开或可画回边的工具。节点图不承载流量守恒，另列水量平衡式。 |
| [多系列折线](gallery/index.html#line/journal) | 用 2017 年回放比较安大略湖实测水位、控制方案和目标。 | x=日期，y=同一高程基准下水位（m），group=实测、模拟控制或季节目标。 | 实测与反事实必须区分，使用同一初值和外部来水。不得用未来实测值修正过往调度。 |
| [单因素敏感性](gallery/index.html#tornado/terrain) | 识别降水、积雪及冰情假设对安大略湖利益相关方损失的影响。 | label=环境因素，low=低输入时损失相对基准增量，high=高输入时同口径增量。 | 预先说明损失如何聚合、各方权重及扰动范围。相关因素不能只凭单因素结果排序定策。 |

### [2024E　财产保险与地标保护](https://www.comap.org/membership/member-resources/item/sustainability-of-property-insurance)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [经验累积分布](gallery/index.html#ecdf/engineering) | 比较两个不同大洲研究区在相同承保口径下的年度损失尾部。 | y=年度总赔付与保额之比，group=地区。每行对应一个历史年或模拟年，分开绘制。 | 超过阈值的概率为 1−F(t)。有限样本的高分位不稳定，注明暴露、时间和灾种口径。 |
| [矩阵热图](gallery/index.html#heatmap/engineering) | 定位哪些灾害频率和保费组合可能触及承保阈值。 | x=灾害频率档，y=保费率档，z=按同一资本与保障条件估计的亏损概率。 | 损失率与偿付能力不同。阈值必须有依据，不宜把缺失格当成低风险。 |
| [点估计与区间](gallery/index.html#interval/journal) | 对比历史地标各保护方案的长期经济代价，辅助写给社区的信。 | label=保护方案，y=净成本中位数，low=第10百分位，high=第90百分位，统一币值基年。 | 不得选题目排除的灯塔。货币成本无法代表全部文化价值，另列保护底线和工期。 |

### [2024F　遏制非法野生动植物贸易](https://www.comap.org/membership/member-resources/item/reducing-illegal-wildlife-trade)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [分支流程图](gallery/index.html#flow/engineering) | 说明选定客户如何在五年内把资源转化为可核验的干预成果。 | source=授权、资源或项目步骤，target=直接产出或阶段性指标，按阶段连边。 | 箭头表达计划依赖，不能证明因果。逐条核对客户权限和指标可观测性。 |
| [区间带](gallery/index.html#band/terrain) | 展示项目对照情景下估计影响的时间走势与不确定范围。 | x=项目年，y=相对无项目基线的指标差中位数，low=下分位，high=上分位。 | 查获数量受执法投入影响，不能直接等同真实贸易量。区分检测率变化与目标变化。 |
| [单因素敏感性](gallery/index.html#tornado/terrain) | 识别哪些资源约束或外部情景更容易使五年目标落空。 | label=情景因素，low=低输入时达标概率变化（百分点），high=高输入时同口径变化。 | 达标标准及阈值要先定义。改变一个变量不涵盖多因素联合作用，也不代表实测成效。 |

## 2025 年

### [2025A　台阶磨损反演](https://www.comap.org/membership/member-resources/item/testing-time-the-constant-wear-on-stairs)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [矩阵热图](gallery/index.html#heatmap/engineering) | 从非破坏测得的踏面磨损分布定位横向通行带，比较单列和并排行走解释。 | x=踏面横向等宽格，y=纵向等宽格，z=相对参照面的磨损深度（mm）。 | 保留物理方向和格距。缺测不能填零，单个凹坑也可能来自修补或材料差异。 |
| [多系列折线](gallery/index.html#line/journal) | 比较不同通行方向和并行人数假设得到的截面曲线与实测形状。 | x=横向位置（cm），y=同一纵向截面的磨损深度（mm），group=实测或候选模式。 | 先统一方向、参照面和仪器误差。截面相似不能唯一识别上下行比例。 |
| [点估计与区间](gallery/index.html#interval/journal) | 展示材料磨耗率和年代假设改变时，使用频次反演结果是否稳定。 | label=材料和年代情景，y=日通行人次中位数，low=下分位，high=上分位。 | 累计磨损可能由多种频次与年数组合产生。区间要注明参数来源和不可辨识性。 |

### [2025B　朱诺旅游承载](https://www.comap.org/membership/member-resources/item/managing-sustainable-tourism)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [双目标前沿](gallery/index.html#pareto/engineering) | 比较朱诺满足承载上限与财政约束的旅游政策，展示收益和环境压力的取舍。 | x=相对目标的净收入缺口（USD/年），y=环境压力指标。两轴均取小，每行一个可行政策。 | 不要把正向净收益直接放进双最小化前沿。只在同一地点、年度和候选集合内比较。 |
| [两列流量图](gallery/index.html#sankey/journal) | 说明新增收入如何分配给基础设施、生态保护和社区项目。 | source=新增收费来源，target=预算用途，weight=分配金额（同一年度 USD）。 | 不得重复计算同一笔钱。流量图只能说明预算去向，投入对下一期承载能力的反馈要另建模型。 |
| [单因素敏感性](gallery/index.html#tornado/terrain) | 检查需求弹性、支出效益等假设对建议游客规模的影响。 | label=参数，low=低参数值对应的最优日客流相对基准变化，high=高值时同口径变化。 | 每次扰动后要重新求解。迁移到另一目的地时重新标定参数和容量，不能照搬排名。 |

### [2025C　奥运奖牌预测](https://www.comap.org/membership/member-resources/item/models-for-olympic-medal-tables)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [点估计与区间](gallery/index.html#interval/journal) | 报告 2028 年金牌及奖牌总数的预测精度。两种指标分图，所有结果附预测区间。 | label=国家或地区代码，y=点预测，low=预测下界，high=预测上界。多国分批或附完整表。 | 模型和分析只用题给数据。预测区间不同于均值置信区间，计数下界不能为负，不能仅选获奖强队。 |
| [观测与预测](gallery/index.html#parity/accessible) | 用按届留出的历史数据检验奖牌预测误差，检查高奖牌数国家是否系统偏离。 | actual=留出届实得奖牌数，pred=仅用之前各届数据预测的奖牌数，group=留出届别（可选）。 | 禁止同届信息泄漏。先处理队伍代码变更、团队项目重复计数和未获奖样本。 |
| [等宽直方图](gallery/index.html#hist/policy) | 呈现下一届首次获得奖牌的队伍总数有多少种可能，支持概率陈述。 | y=每次联合模拟中首次获奖的队伍数，图注列出主要取值的概率和模拟次数。 | 不能把个人获奖行数当成队伍数。离散取值很少时按整数另做频数表，并说明各队依赖。 |

### [2025D　巴尔的摩交通网络](https://www.comap.org/membership/member-resources/item/a-roadmap-to-a-better-city)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [平面路线](gallery/index.html#route/night) | 比较巴尔的摩大桥断连、重建或公交改造前后的代表性路径。 | x=投影东坐标，y=投影北坐标，step=沿真实可通行路径的顶点序号，group=网络情景。 | 按道路几何补全转弯，不能用直线连端点充当道路。路段车流量不等于起讫需求。 |
| [双端点比较](gallery/index.html#paired/mono) | 按同一批社区比较公交或步行项目实施前后的出行可达性。 | label=社区，a=基准情景到目标设施的时间（min），b=改造后同口径时间（min）。 | 起讫点、出发时段和换乘假设需一致。失去可达性的社区要单列，不能删去。 |
| [排序条形](gallery/index.html#bar/policy) | 给市长展示推荐项目在不同群体间如何分配时间收益和负担。 | label=利益相关群体，y=基准时间减方案时间（min/次），正值表示节省。 | 不可把安全、时间、成本混成一条无单位横轴。另报安全指标、施工期扰动及群体权重。 |

### [2025E　农业生态与有机管理](https://www.comap.org/membership/member-resources/item/making-room-for-agriculture)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [多系列折线](gallery/index.html#line/journal) | 比较常规管理、减少化学依赖和物种回归等情景下同一生态指标的季节路径。 | x=连续月份，y=指定组分相对丰度，group=管理情景。不同组分分别绘图。 | 区分正常季节性与失稳，保持相同初值、农业周期和基准。勿把模型丰度表述为实测。 |
| [箱线与观测点](gallery/index.html#box/terrain) | 比较多次模拟中各情景的稳定性差异，检查中位收益是否伴随更高波动。 | group=管理或物种组合，y=固定窗口内变异系数。每行一次独立运行。 | 同一条时间序列的月份不能当作独立重复。均值接近零时变异系数失去解释力。 |
| [双目标前沿](gallery/index.html#pareto/engineering) | 比较在产量底线下可行的有机管理方案，给农户说明成本与生态取舍。 | x=年化净成本（同币值/公顷），y=生态损失指标。方向均为越小越好。 | 生态指标权重需有依据。不同作物、面积和周期不可直接混用，前沿不等于唯一推荐。 |

### [2025F　网络安全政策评估](https://www.comap.org/membership/member-resources/item/cyber-strong)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [分组散点](gallery/index.html#scatter/accessible) | 检视各国公开汇总的案件报告率与互联网覆盖率之间的关联。 | x=互联网普及率（%），y=每十万联网用户报告案件数，group=公开收入组别（可选）。 | 报告渠道、统计口径和漏报差异会改变图形。相关性不代表政策效果。 |
| [多系列折线](gallery/index.html#line/journal) | 观察政策采用前后，已有政策地区与可比参照组的汇总指标走势。 | x=相对政策采用年份，y=口径一致的报告率，group=采用组或可比参照组。 | 对照组需使用匹配的事件时间。检查采用前趋势、同期事件与报告制度变化，不能用前后差直接断言因果。 |
| [点估计与区间](gallery/index.html#interval/journal) | 向非技术政策读者呈现若干措施与结果指标的估计关联及不确定性。 | label=政策措施，y=相对同一基准的调整后差异，low=区间下界，high=区间上界。 | 报告数据覆盖和估计前提。题目要求不另创网络安全度量，不用综合排名取代政策分析。 |

## 2026 年

### [2026A　手机电池耗电](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_A.pdf)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [多系列折线](gallery/index.html#line/journal) | 对照不同使用情景的荷电状态轨迹，检查连续时间模型在何时到达耗尽阈值。 | x=开机后时间（h），y=荷电状态（%），group=负载情景。不同初始电量分别成图。 | 仅拟合离散曲线无法满足连续时间要求。说明物理方程、阈值与数据的开放许可，阈值后不外推负电量。 |
| [残差诊断](gallery/index.html#residual/journal) | 检查剩余续航时间是否在重负载或老化设备上系统偏高。 | actual=实测到阈值时间（h），pred=模型预测到阈值时间（h），group=设备状态或使用情景。 | 只在有实测依据时画验证残差。未耗尽样本属于删失数据，不能拿观测截止时刻当作耗尽。 |
| [单因素敏感性](gallery/index.html#tornado/terrain) | 评估亮度、网络功耗和有效容量等设定对续航建议的影响。 | label=参数，low=低输入时到阈值时间减基准（h），high=高输入时同口径变化。 | 按有依据的可行范围扰动。技术参数的敏感性与用户实际可控的改进空间需分开解释。 |

### [2026B　月球基地运输](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_B.pdf)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [多系列折线](gallery/index.html#line/journal) | 比较太空电梯、传统火箭、混合三类方案从 2050 年起何时达到交付目标。 | x=年份，y=累计抵达月面物资（百万公吨），group=运输方案。 | 太空电梯方案有转运环节。不能把到达锚点的质量计入月面，也不能重复累计转运。 |
| [双目标前沿](gallery/index.html#pareto/engineering) | 比较满足交付、供水和环境约束的备选组合，权衡成本与完工时间。 | x=同一币值基准的总运输成本，y=完成建设所需年数。每行一个可行运输组合。 | 明确补水需求与建设物资的时间边界。排放若是独立目标，二维前沿不能代表完整三目标结论。 |
| [经验累积分布](gallery/index.html#ecdf/engineering) | 考察非理想工况下按期完工的可靠性，辅以一年供水的保障评估。 | y=模拟完工时长（年），group=运输策略。每行一次完整的运行结果。 | 未在窗口内完工时不能删去失败轨迹。存在右删失就改画带风险集的生存分析结果。 |

### [2026C　观众投票与赛制](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_MCM_Problem_C.pdf)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [点估计与区间](gallery/index.html#interval/journal) | 显示在已知评委分和淘汰信息下，单周各组合的观众票份额有多大辨识空间。 | label=同一周的参赛组合，y=估计票份额，low=可行下界，high=可行上界。 | 反推票份额是模型结果。可行区间不能写成置信区间，已淘汰、缺评委和不淘汰周要区分。 |
| [双端点比较](gallery/index.html#paired/mono) | 按季比较排名法与百分比法对观众偏好的响应，定位结果差异。 | label=赛季，a=排名法下的观众偏好一致率，b=百分比法下同口径一致率。 | 两法在同一组反推票样本上重放。明确定义一致率，评委二选一规则和制度切换年份应做敏感性检验。 |
| [矩阵热图](gallery/index.html#heatmap/engineering) | 检视选手特征与舞伴因素对评委评分和观众票份额的方向差异。 | x=两类响应指标，y=特征名，z=同一标准化口径的效应估计。 | 分值和票份额不能直接比原始系数。报告区间、组合选择与赛季混杂，不把关联写成因果。 |

### [2026D　职业球队运营](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_ICM_Problem_D.pdf)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [双目标前沿](gallery/index.html#pareto/engineering) | 比较符合联盟规则和预算的阵容策略对竞技表现及经营结果的影响。 | x=目标利润减预计利润（同币值），y=预计败场数。每行一个可行阵容与运营方案。 | 两轴都应最小化。明确赛季、薪资与联盟约束，利润缺口的符号不能反转。 |
| [区间带](gallery/index.html#band/terrain) | 展示杠杆调整策略下赛季内现金余额的不确定性，检查低位情景是否承压。 | x=赛季内月份，y=期末现金余额中位数，low=低分位，high=高分位，group=管理策略。 | 余额与流量不能混称。注明债务偿付与收入确认时间，区间不能替代违约概率。 |
| [双端点比较](gallery/index.html#paired/mono) | 向管理层说明关键球员伤缺后，原计划与应急方案的差异。 | label=同一伤停情景，a=原方案预期胜场，b=调整方案预期胜场。经营指标另图。 | 用同一赛程和伤停时长配对。避免把额外预算、扩军和赛程差异误记为替补作用。 |

### [2026E　被动式建筑遮阳](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_ICM_Problem_E.pdf)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [矩阵热图](gallery/index.html#heatmap/engineering) | 比较不同月份与时段的遮阳收益，检查冬季可利用日照是否被过度遮挡。 | x=当地小时档，y=月份，z=基准减改造后的平均得热功率（W/m²）。分建筑和朝向。 | 网格要按时间顺序输入。区分无日照与缺测，不能只用冬夏至正午代表整个学年。 |
| [多系列折线](gallery/index.html#line/journal) | 检查高纬校区热容量设计是否减缓室温波动并推迟峰值。 | x=连续模拟时刻（h），y=室内温度（°C），group=热质量或遮阳方案。 | 保持相同室外气象、使用和通风条件。单日曲线无法代表学年供暖或制冷负荷。 |
| [双目标前沿](gallery/index.html#pareto/engineering) | 选择在采光需求约束下兼顾供暖与制冷的改造或新建方案。 | x=学年供暖负荷（kWh/m²），y=学年制冷负荷（kWh/m²）。按校区、建筑分图。 | 统一能量边界和使用面积，区分设备耗电与热负荷。采光约束、地域迁移和极端天气另核对。 |

### [2026F　生成式 AI 与职业教育](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/2026_ICM_Problem_F.pdf)

| 图型 | 要回答的问题 | 字段与坐标 | 容易误用之处 |
| --- | --- | --- | --- |
| [区间带](gallery/index.html#band/terrain) | 展示三类职业在不同生成式 AI 采用路径下的就业需求区间，支撑招生建议。 | x=年份，y=职业需求指数中心值，low=情景下限，high=情景上限，group=职业。 | 相同基年归一后仍需补绝对岗位数。情景包络不等于概率区间，任务暴露不等于岗位流失。 |
| [排序条形](gallery/index.html#bar/policy) | 按院校展示课程调整时可投入或需腾挪的教学时数。 | label=课程模块，y=建议方案减现有方案的学时。为三所院校分别作图。 | 先保证总学时、师资和培养目标可行。不能把调整学时直接解读为毕业生就业增益。 |
| [单因素敏感性](gallery/index.html#tornado/terrain) | 判断除就业外的目标如何影响建议，例如资源消耗、可负担性或原创归属。 | label=指标权重，low=低权重时推荐方案相对备选的得分差变化，high=高权重时同口径变化。 | 权重变化后按同一规则归一，交代基准得分差和排名翻转阈值。不能将单校结论直接推广到行业。 |
