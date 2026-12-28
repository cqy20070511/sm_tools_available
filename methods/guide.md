# 美赛算法手册

先按任务查找方法。每一节都给出方法原理和本地代码实际实现的范围。例如蒙特卡洛可以使用多种分布，库里的短例只计算相关需求与运力产生的缺口。

[使用说明](README.md) · [扩展 40 讲](extended.md) · [真实赛题实验](studies/README.md) · [开源资源选择](sources.md)

## 根据问题选择

[COMAP 官方题型说明第 13 页](https://www.comap.com/images/blog/MCM-ICM_InfoSession_1-2026.pdf#page=13)给出近年类别。以下工作建议和模型映射由本项目整理。题面要求优先于字母。

### A · 连续数学 · Continuous Math

从物理量、作用机制和守恒关系预测一个系统怎样随时间或空间改变。

先画系统边界，把可观测量、未知参数、外部输入分开。每条假设都要对应一个方程项或边界条件。

**难点**　短期数据常能拟合出多组参数。若磨损量只识别“频次 × 单次损耗”，独立估计二者需要额外测量。

**算法要求**　需要能写出变化率、数值积分并区分离散误差和参数误差。若不可辨识，就报告可辨识的参数组合或范围。

**步骤**　给出量纲、正负号和状态上下界 → 建立常率、平衡态或解析解基线 → 列微分或差分方程，再用独立测量约束参数 → 更改时间步和边界条件，检查守恒及预测误差 → 把不确定性传到实际关心的阈值时刻

**交付**　系统示意图与变量单位表、实测与模拟轨迹、残差、极端工况与适用范围

**可尝试**　[常微分方程 ODE](#ode)、[偏微分方程与有限差分](#pde)、[非线性约束优化](#nonlinear)、[状态空间与卡尔曼滤波](#state_space)、[蒙特卡洛模拟](#monte_carlo)、[敏感性分析与参数筛选](#sensitivity)

- [2024 A 资源条件与性别比例，比较反馈强弱](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)
- [2025 A 台阶磨损，从空间剖面反推使用行为](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)
- [2026 A 手机电量，按功耗分解比较耗尽时间](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)

### B · 离散数学 · Discrete Math

在有限资源和大量组合中选择位置、顺序、数量或行动时刻。

区分决策与外部情景，列出不可违反的约束。先构造一份可行方案，再讨论它有多好。

**难点**　模型规模可能随地点、时段、车辆数量同时增长。启发式算法很快，但很难证明结果距离最优有多远。

**算法要求**　会构造二元变量、连接约束和松弛下界。需求可分割时尝试线性规划，必须整件分配时保留整数性。

**步骤**　定义决策单位、时间粒度和资源总量 → 手算极小实例并写一个先到先得的基线 → 优先检查是否可化为流、动态规划或整数规划 → 独立重算每条约束并记录求解时间与界 → 在需求冲击、延误和容量下降下复验

**交付**　可执行的时间表、路线或分配表、基线与求解结果的同口径成本、可行性、最优性差距和压力测试

**可尝试**　[混合整数线性规划 MILP](#milp)、[动态规划与贝尔曼递推](#dynamic_programming)、[最短路径与可达性](#shortest_path)、[最小费用流与容量约束](#flow)、[设施选址与 p-中位模型](#facility)、[启发式搜索与 2-opt](#heuristic)、[仿真优化与策略筛选](#simulation_optimization)、[有限情景鲁棒优化](#robust)

- [2024 B 潜水器搜索，将位置不确定性接入搜索计划](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)
- [2025 B 可持续旅游，评估客流政策及资金回投](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)
- [2026 B 月球运输，比较不同运力和可靠性情景](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)

### C · 数据洞察 · Data Insights

通过题给数据解释规律、检验主张或预测尚未观测的结果。

确定一行代表谁、目标何时可见、允许哪些外部信息。把评估方式写在特征工程之前。

**难点**　重复个体、跨年规则变化和赛后统计都可能造成泄漏。只有名次或淘汰结果时，潜在分数往往无法唯一反推。

**算法要求**　熟悉按组和滚动验证、校准及误差分解。计数、比例、排名使用不同损失与约束，少样本先降低自由度。

**步骤**　逐字段检查单位、键、缺失机制和题面数据限制 → 冻结按时间或对象划分的验证集 → 建立均值、上期值或简单回归基线 → 同一划分比较候选，分析最大误差分组 → 报告区间、校准和不能由数据支持的推断

**交付**　数据处理与排除记录、样本外对照表及误差分布、预测区间或可行解范围

**可尝试**　[多元线性回归](#regression)、[泊松回归与计数模型](#glm)、[混合效应与部分汇聚](#mixed_effects)、[随机森林与非线性预测](#tree)、[聚类与分群诊断](#clustering)、[主成分分析 PCA](#pca)、[时间序列与滚动回测](#time_series)、[状态空间与卡尔曼滤波](#state_space)、[生存分析与 Kaplan–Meier 估计](#survival)、[贝叶斯更新与 Beta–二项模型](#bayesian)、[Bootstrap 重抽样区间](#bootstrap)

- [2024 C 网球势头，按比赛留出并构造无势头对照](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)
- [2025 C 奥运奖牌，按届回测并检查总量](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)
- [2026 C 综艺投票，反推可行分布并比较规则](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)

### D · 网络科学或运筹学 · Network Science or Operations Research

把相互依赖的节点、资源和参与者连接到可执行的决策。

先证明图中的边代表真实关系。若核心是运营调度，直接描述状态转移、预算和资源配置。

**难点**　局部最短路可能导致全网拥堵，中心性靠前也不一定意味着干预收益最高。多个部门的目标经常冲突。

**算法要求**　需要选择正确的路径、流、图指标或调度模型。用删边、重路由或策略回放验证实际效果。

**步骤**　定义节点、边、方向、成本、通量或可控动作 → 复原现状并核对总流量、预算和时间 → 求候选方案和资源瓶颈 → 模拟故障与替代路径，分群体看服务损失 → 给出实施顺序和触发阈值

**交付**　网络图或运营流程图、流量守恒、预算核对与瓶颈、按群体分列的收益和损失

**可尝试**　[网络中心性与失效试验](#network)、[最短路径与可达性](#shortest_path)、[最小费用流与容量约束](#flow)、[线性规划 LP](#lp)、[混合整数线性规划 MILP](#milp)、[排队与离散事件仿真](#queue)、[设施选址与 p-中位模型](#facility)、[动态规划与贝尔曼递推](#dynamic_programming)、[多目标优化与帕累托前沿](#multiobjective)、[有限情景鲁棒优化](#robust)

- [2024 D 五大湖水位，连接库存、流量与调度](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)
- [2025 D 城市道路，评估中断和改线](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)
- [2026 D 体育经营，把运营动作与长期绩效相连](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)

### E · 环境科学 · Environmental Science

跨时间和空间尺度衡量环境过程、工程干预和人类活动之间的影响。

先定功能单位、地理边界、时间跨度和无干预情景，保持各方案口径一致。

**难点**　阈值、时滞和季节性会改变长期结论。单一综合分数会掩盖极端损失和区域差异。

**算法要求**　需要过程建模、单位换算和情景分析。空间数据要检查邻接结构，存在阈值时需报告跨阈概率或范围。

**步骤**　梳理输入、存量、输出和反馈 → 按地区、季节或设施校准基线 → 评估多个情景与物理边界 → 同时报告环境量、成本与尾部损失 → 更换气候、尺度或偏好，列出决策翻转点

**交付**　系统边界与反馈图、情景轨迹及极端结果、成本与环境影响的权衡图

**可尝试**　[系统动力学与存量流量](#system_dynamics)、[常微分方程 ODE](#ode)、[偏微分方程与有限差分](#pde)、[空间自相关与 Moran’s I](#spatial)、[蒙特卡洛模拟](#monte_carlo)、[多目标优化与帕累托前沿](#multiobjective)、[有限情景鲁棒优化](#robust)、[敏感性分析与参数筛选](#sensitivity)

- [2024 E 财产保险，关注情景损失尾部](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)
- [2025 E 农业生态，比较土地利用反馈](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)
- [2026 E 被动遮阳，对比季节和朝向](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)

### F · 政策分析 · Policy

为具体决策者在不确定条件下比较可执行政策，并说明谁受益、谁承担成本。

从政策杠杆、资源、实施责任人和评价时点出发，分清事实证据、行为假设与价值判断。

**难点**　政策相关性可能来自选择偏差。不同群体的接受程度会反过来改变实际效果，权重没有唯一正确答案。

**算法要求**　只有存在可信比较组及识别假设时才给因果解释。资料不足可用区间情景和稳健排序，报告不确定项的影响。

**步骤**　写清现状、利益相关者和反事实问题 → 用数据或文献确定可核验证据与参数范围 → 先筛预算和公平底线，再比较净收益、分布和风险 → 更换政策权重及参与率，找出结论变化条件 → 给出试点、监测指标和退出机制

**交付**　政策备忘录或题面要求的目标材料、分群体影响与实施成本、风险触发条件、监测和复评安排

**可尝试**　[双重差分与因果识别](#causal)、[双矩阵博弈与纳什均衡](#game_theory)、[多智能体仿真 ABM](#agent_based)、[多目标优化与帕累托前沿](#multiobjective)、[层次分析法 AHP](#ahp)、[TOPSIS 多指标排序](#topsis)、[有限情景鲁棒优化](#robust)、[敏感性分析与参数筛选](#sensitivity)

- [2024 F 野生动物贸易治理，比较干预与资源约束](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)
- [2025 F 数字安全政策，检查指标及报告偏差](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)
- [2026 F 生成式 AI 与教育，对专业和人群分组评估](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)

## 按方法查找

| 方法 | 解决什么问题 | 对照方案 |
|---|---|---|
| [常微分方程 ODE](#ode) | 只要知道此刻还剩多少、下一秒流入和流出多少，就能一步步算出整个变化轨迹。 | 固定功率耗尽时间 (E₀−E阈)/P₀。 |
| [偏微分方程与有限差分](#pde) | 把空间切成小格，每个格子会向邻居传热。只有空间差异会影响结论时才值得增加这层复杂度。 | 忽略空间差异的集中参数模型。 |
| [蒙特卡洛模拟](#monte_carlo) | 把不确定输入按有依据的概率规律抽很多次，统计结果有多常越界。 | 固定输入中位数的单次计算，另列高低两端情景。 |
| [离散马尔可夫链](#markov) | 先把连续过程归为少数状态，再问处在某状态时下一步最可能去哪。 | 下一步状态保持不变的持续性模型。 |
| [多智能体仿真 ABM](#agent_based) | 给每个个体一条能说明理由的行动规则，让群体结果从重复互动中产生。 | 只由总体平均采纳概率驱动的独立个体模型。 |
| [系统动力学与存量流量](#system_dynamics) | 跟踪存量怎样因流入和流出改变，再把存量对未来流量的反作用画回图里。 | 保持输入和输出率不变的线性累积。 |
| [排队与离散事件仿真](#queue) | 记录每个顾客何时到、哪台服务台最早空闲，就能计算等待时间和排队尾部。 | 无排队下的服务时长，或满足假设时的解析排队模型。 |
| [线性规划 LP](#lp) | 每单位资源的收益和消耗固定，直接决定连续数量，使总收益最大或总成本最低。 | 按单位稀缺资源净收益从高到低填满的可行方案。 |
| [混合整数线性规划 MILP](#milp) | 有的量能分割，有的决策只能开或关。用整数变量把两类选择连起来。 | 连续松弛给最小化问题下界，可行贪心分配给上界。 |
| [非线性约束优化](#nonlinear) | 设计变量变化时，成本或效果可能弯曲并相互作用。用带约束的搜索寻找可行低点。 | 均匀网格中满足要求的最低成本点。 |
| [多目标优化与帕累托前沿](#multiobjective) | 如果省钱的方案更慢，就把各种可接受的折中列出来，让决策者看到再快一天的代价。 | 单独优化各目标得到两端参照。 |
| [启发式搜索与 2-opt](#heuristic) | 从一条可走的巡回路线开始，每次尝试翻转一段访问顺序，保留会缩短路线的改动。 | 固定起点的最近邻路线。 |
| [动态规划与贝尔曼递推](#dynamic_programming) | 先算最后一步还剩多少资源时该怎么用，再倒着推回今天。 | 各阶段都选当期边际收益最高的贪心策略。 |
| [最短路径与可达性](#shortest_path) | 地图上每条边标注实际通行代价，从起点向外逐步确定最便宜的到达方式。 | 当前实际路径或无封路时最短路径。 |
| [最小费用流与容量约束](#flow) | 同一批货可以分路走。每个中转点把收到的货发出去，任何道路都不能超载。 | 可行的现有调拨计划，或忽略容量后的最低运输成本下界。 |
| [设施选址与 p-中位模型](#facility) | 从备选点里开固定数量的站，让需求加权后的总出行时间尽可能低。 | 按需求量在最繁忙地点设站的简单方案。 |
| [网络中心性与失效试验](#network) | 一座桥是否关键，要看临时撤掉它后有多少人需要绕路或无法到达。 | 度数排序与无失效状态。 |
| [多元线性回归](#regression) | 在其他已观测变量保持不变时，估算一个解释变量变化与平均结果之间的关系。 | 预测训练均值，若主要关心 MAE 也报告训练中位数。 |
| [泊松回归与计数模型](#glm) | 对次数建模时，先区分每个对象拥有多少次机会，再比较单位机会下的事件率。 | 训练期总次数除以总暴露量，再乘各对象机会数。 |
| [混合效应与部分汇聚](#mixed_effects) | 每个队伍有自己的起点，数据少的队伍向总体平均值收缩，数据多的保留更多个性。 | 忽略分组的合并回归及各组独立均值。 |
| [随机森林与非线性预测](#tree) | 大量树在不同样本和特征上学习分叉规则，再对结果取平均，适合存在阈值和交互的预测。 | 同一划分下的中位数和线性回归。 |
| [聚类与分群诊断](#clustering) | 把特征相近的对象放在一起，再用原始单位描述每组的共同特点。 | 不分群的总体分布，或已有业务分组。 |
| [主成分分析 PCA](#pca) | 用少数几根互相垂直的新坐标轴，尽量保留原来多项指标的差异。 | 原始指标或每组高度相关变量保留一列。 |
| [时间序列与滚动回测](#time_series) | 模拟真实预测时点，每次只看过去，向后预测同样长的一段，与简单延续规则逐次比较。 | 无周期时沿用末值，有周期时复用上一个周期同位置观测。 |
| [状态空间与卡尔曼滤波](#state_space) | 测量会抖动，真实状态也会变。先根据上一步估计今天，再用新测量纠正偏差。 | 上一次观测或固定窗口移动平均。 |
| [生存分析与 Kaplan–Meier 估计](#survival) | 观察结束时仍未发生目标事件的对象也有信息，它们至少已持续到最后一次观察。 | 无删失的完整样本经验分布作为特例核验。 |
| [贝叶斯更新与 Beta–二项模型](#bayesian) | 把对成功率已有的有限证据和新的成功、失败次数合起来，少量观测时保留较宽的不确定区间。 | 样本成功率与弱信息先验更新。 |
| [Bootstrap 重抽样区间](#bootstrap) | 把现有样本当作经验总体，按原采样单位反复有放回地抽取，观察统计量在样本之间如何波动。 | 均值的解析标准误或独立重复样本。 |
| [双重差分与因果识别](#causal) | 把实施政策前后的变化减去同期对照组的变化，尝试扣除两组共同经历的冲击。 | 只看处理组前后差，列明未扣除的共同变化。 |
| [层次分析法 AHP](#ahp) | 让决策者逐对回答“哪项更重要、重要多少”，再检查这些判断是否互相矛盾。 | 等权和各利益方独立的权重情景。 |
| [熵权法](#entropy) | 一个指标在所有选项间几乎相同，就很难用它区分选项。熵权按这种区分能力分配权重。 | 等权，另列只采用核心指标时的结果。 |
| [TOPSIS 多指标排序](#topsis) | 先定义每项指标的理想与最差水平，再看哪组方案既接近理想又远离最差。 | 统一尺度后的等权加总，以及逐指标支配关系。 |
| [模糊隶属度与分级评价](#fuzzy) | 把“风险高低”之间的硬切线换成一条平滑过渡带，允许同一观测部分属于相邻等级。 | 基于明确阈值的分段等级。 |
| [双矩阵博弈与纳什均衡](#game_theory) | 一方改变行动后，另一方也会重新选择。先找双方都没有单独改动动机的策略组合。 | 不考虑对方反应的静态最优动作，以及联合总收益最大方案。 |
| [有限情景鲁棒优化](#robust) | 同时面对几种可能的未来，挑一个即使最不利情景出现也能接受的方案。 | 在名义需求下成本最小的方案。 |
| [敏感性分析与参数筛选](#sensitivity) | 逐个调整有依据的输入范围，看哪些参数会把结果或建议推向不同方向。 | 原始基准情景及物理上可行的高低组合。 |
| [空间自相关与 Moran’s I](#spatial) | 先定义谁是邻居，再问相邻区域是否比随机摆放时更相似。 | 对照随机置换及无空间项模型的残差。 |
| [仿真优化与策略筛选](#simulation_optimization) | 先让各方案经历同一批随机冲击以公平比较，再用一批全新的情景确认入选方案。 | 事先指定的现行策略，拥有与候选相同的情景和成本口径。 |
| [非线性最小二乘与参数反演](#inverse) | 先写出参数如何生成观测，再倒过来寻找能解释实测曲线的一组参数。 | 固定一个难识别参数后的一参数模型。 |
| [保形三次插值 PCHIP](#interpolation) | 用相邻观测之间的局部形状补齐空格，减少普通高次曲线在拐点附近的过冲。 | 分段线性插值。 |
| [置换检验与零模型](#hypothesis) | 在零假设成立时重新排列允许交换的标签，看看和实际差异一样极端的结果多常出现。 | 由题意指定的无记忆、无处理或随机分配模型。 |
| [Bradley–Terry 两两胜负模型](#ranking) | 对手实力不同，单看胜率可能误判强弱。用每一场对战直接估算双方能力差。 | 双方各半概率或经平滑的历史胜率。 |
| [容量约束车辆路径 CVRP](#route) | 把订单分给多辆车，每辆从同一仓库出发并返回，既不能超载也不能漏送。 | 顺序装载后按输入顺序访问的可行路线。 |
| [灰色预测 GM(1,1) 与小样本基线](#grey) | 短序列若近似单调且相对增速平稳，可先累加压低波动，再拟合简洁的指数型趋势作为候选。 | 末值延续或短期线性漂移。 |
| [逻辑回归与概率校准](#logistic) | 把多个因素的线性组合压缩到 0 与 1 之间，输出一个可核验的事件概率。 | 对所有对象预测训练集发生率。 |

## ode

### 常微分方程 ODE

只要知道此刻还剩多少、下一秒流入和流出多少，就能一步步算出整个变化轨迹。

**练习情境**　手机按恒功耗和随电量变化的附加损失放电，预测何时进入低电量模式。

**原理**　写出初值问题 dx/dt = f(t,x,θ)，按题意添加阈值事件。模板用 dE/dt = −P₀−kE，E 的单位为 Wh，时间为 h。

**前提**　状态量足以表示历史，外部输入在求解时间段内已知或有情景。突变要分段建模。

**输入**　初值、外部输入曲线、参数范围、观测时刻、目标阈值。

**输出**　状态轨迹、首次到达阈值的时间，或在观察期内未到达。

1. 列每项量纲并检查方向
2. 用简化工况求解析解
3. 分段积分并检测越界
4. 保留独立工况检验

**对照**　固定功率耗尽时间 (E₀−E阈)/P₀。

**易错处**　拟合准确也可能有参数互相抵消。积分越过零点会产生没有物理意义的负存量。

**怎样核验**　将 k 设为 0 与解析解比较，再收紧容差并检查阈值时刻的变化。

**怎样检查敏感性**　分别改变初始容量、负载与损耗率，报告阈值时间的区间和排序。

**计算代价**　低。刚性系统可比较 Radau、BDF 与自适应显式积分的收敛情况。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L14)

`ode(initial, power, k, horizon, threshold=0.0, points=41, rtol=1e-08)`

dE/dt = -power - k E。输入依次为初始 Wh、恒定 W、损耗率 1/h、观察期 h、停止阈值 Wh。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Under [load profile], the state reached [threshold] after [time]. Halving the solver tolerance changed that estimate by [amount].

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) · [github.com · 2](https://github.com/AllenDowney/ModSimPy)

[回到索引](#按方法查找)

## pde

### 偏微分方程与有限差分

把空间切成小格，每个格子会向邻居传热。只有空间差异会影响结论时才值得增加这层复杂度。

**练习情境**　比较等厚材料包层在局部升温后的温度传播速度。

**原理**　一维热方程 ∂u/∂t = α∂²u/∂x²。显式中心差分用 r = αΔt/Δx² 加权左右温差，在此模板下要求 r ≤ 1/2。

**前提**　均匀介质、常系数、一维近似和给定端点温度成立。多维问题的稳定约束另算。

**输入**　初始剖面、长度、扩散系数、两端边界和模拟时长。

**输出**　各位置随时间的温度、峰值、梯度或超限区域。

1. 画空间边界和热源
2. 取网格与满足稳定条件的步长
3. 同步更新内点后施加边界
4. 加密网格复算

**对照**　忽略空间差异的集中参数模型。

**易错处**　显式步长过大时会出现震荡。固定端点允许热量交换，不能强行要求全域热量守恒。

**怎样核验**　以两端为零的正弦初值核验解析衰减 exp(−απ²t/L²)，记录最大误差。

**怎样检查敏感性**　比较扩散系数、边界值和不同空间分辨率下的峰值。

**计算代价**　中。显式一维网格的空间步长减半后，固定时长的运算量约增至八倍。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L43)

`pde(initial, length, alpha, dt, steps, snapshots=5)`

均匀一维杆的显式热传导。初始剖面含两个固定温度端点，alpha 单位为长度²/时间。

**英文句式**　用实际输出填空。未做的实验不要写入。

> We refined the grid from [n] to [m] points while preserving the stability bound. Peak temperature changed by [difference].

[people.math.sc.edu · 1](https://people.math.sc.edu/Burkardt/py_src/fd1d_heat_explicit/fd1d_heat_explicit.html)

[回到索引](#按方法查找)

## monte_carlo

### 蒙特卡洛模拟

把不确定输入按有依据的概率规律抽很多次，统计结果有多常越界。

**练习情境**　运输需求与可用运力同时波动，估计短缺概率和缺口分位数。

**原理**　独立样本的均值估计期望，均值标准误约为 s/√N。输出分位数描述情景波动，标准误描述模拟精度。

**前提**　分布、相关性和极端值范围有依据。只有上下界时先做情景分析。

**输入**　联合分布或抽样器、计算模型、样本量、随机种子和风险阈值。

**输出**　均值、尾部分位数、越界比例与模拟标准误。

1. 写清分布来源与相关结构
2. 固定种子生成联合样本
3. 逐次运行并保留失败原因
4. 比较加倍样本后的结论

**对照**　固定输入中位数的单次计算，另列高低两端情景。

**易错处**　把相关输入独立抽样会低估或高估风险。零次越界仍可能存在小概率事件。

**怎样核验**　与可解析特例对照，换种子复算，并给稀有事件比例附二项区间。

**怎样检查敏感性**　替换尾部分布和输入相关系数，检查超标概率变化。

**计算代价**　随样本数线性增长。想让均值标准误约减半，通常需四倍独立样本。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L63)

`monte_carlo(demand_mean, demand_sd, capacity_mean, capacity_sd, n=10000, rho=0, seed=42)`

需求与容量由相关正态变量生成，负值截为零。均值和标准差指截断前的参数。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Across [N] simulated scenarios, [fraction] exceeded [limit]. The Monte Carlo standard error for that fraction was [SE].

[numpy.org · 1](https://numpy.org/doc/stable/reference/random/generator.html) · [web.stanford.edu · 2](https://web.stanford.edu/class/ee365/lectures/mc.pdf)

[回到索引](#按方法查找)

## markov

### 离散马尔可夫链

先把连续过程归为少数状态，再问处在某状态时下一步最可能去哪。

**练习情境**　将设备状态分为正常、降级、停运，估计下周停运概率。

**原理**　行随机矩阵 P 满足 Pᵢⱼ = Pr(Xₜ₊₁=j | Xₜ=i)，行向量分布按 pₜ₊₁=pₜP 推进。

**前提**　当前状态能代表预测所需的历史，同一矩阵适用于考察期。长期收敛另需检查链的结构。

**输入**　等间隔的状态序列或已校准转移矩阵、初始分布与预测步数。

**输出**　每步状态概率、有限期占比、吸收概率或平稳候选分布。

1. 定义状态且保证互斥完备
2. 按个体统计转移，避免跨样本拼接
3. 核验行和与空行
4. 矩阵迭代后比较实际频率

**对照**　下一步状态保持不变的持续性模型。

**易错处**　状态过细使转移稀疏。周期链会震荡，多个吸收类可导致长期结果依赖初值。

**怎样核验**　留出后续序列，用对数损失或 Brier 分数比较一步预测，再核验多步概率。

**怎样检查敏感性**　改变状态分箱、平滑强度和初始状态，检查长期占比是否大幅变化。

**计算代价**　低。稠密矩阵每步约 O(K²)，状态多时可用稀疏矩阵。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L84)

`markov(P, initial, steps)`

P[i,j] 是从 i 到 j 的概率，每行和为 1。initial 是初始行分布。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Starting in [state], the estimated probability of [outcome] after [horizon] was [p], compared with [benchmark].

[python.quantecon.org · 1](https://python.quantecon.org/finite_markov.html)

[回到索引](#按方法查找)

## agent_based

### 多智能体仿真 ABM

给每个个体一条能说明理由的行动规则，让群体结果从重复互动中产生。

**练习情境**　模拟推广补贴在不同社区连接方式下能否产生持续采纳。

**原理**　定义个体状态 xᵢ、邻居 Nᵢ 和更新函数 xᵢ(t+1)=g(xᵢ(t),Nᵢ(t),θᵢ)。模板演示网络上的异质采纳阈值。

**前提**　能够解释行为阈值、关系网络和传播方向，关键行为可由数据或情景约束。

**输入**　交互网络、个体属性或其分布、种子用户和更新节奏。

**输出**　采纳曲线、群体差异、稳定状态以及重复试验的离散程度。

1. 先复现无互动基线
2. 定义局部可见信息
3. 固定同步或异步顺序
4. 重复运行并核验微观和宏观特征

**对照**　只由总体平均采纳概率驱动的独立个体模型。

**易错处**　相同宏观曲线可能来自不同微观规则。任意指定阈值会把预设结论写进结果。

**怎样核验**　核对无连边、全采纳和高阈值等极端情况，再比较多组真实分布。

**怎样检查敏感性**　更换网络结构、初始采纳者位置和更新顺序，观察扩散门槛。

**计算代价**　中到高。每轮至少遍历参与节点及关联边，多情景需重复计算。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L98)

`agent_based(adjacency, thresholds, initial, steps)`

同步、不可逆阈值采纳。第 i 行是 i 对其他人的关注权重。孤点不会自发采纳。

**英文句式**　用实际输出填空。未做的实验不要写入。

> With [rule] and [network], adoption reached [share] by [time]. Changing [assumption] shifted the result by [amount].

[mesa.readthedocs.io · 1](https://mesa.readthedocs.io/stable/) · [github.com · 2](https://github.com/mesa/mesa)

[回到索引](#按方法查找)

## system_dynamics

### 系统动力学与存量流量

跟踪存量怎样因流入和流出改变，再把存量对未来流量的反作用画回图里。

**练习情境**　景区将部分收入投向维护，观察客流超过承载能力的持续时间。

**原理**　存量 Sₜ₊₁=Sₜ+Δt(输入率−输出率)。模板让维护投入经过一阶时滞逐步改变承载力。

**前提**　聚合变量能反映主要机制。存量、年流量和一次性总量的单位可转换。

**输入**　初始存量、流率系数、反馈方向、滞后时间、决策曲线和时间步。

**输出**　情景轨迹、超载持续时间、收支平衡误差和长期稳态。

1. 先画带符号的因果环
2. 将关系改写为存量流量方程
3. 引入有依据的时滞
4. 与不干预轨迹并列

**对照**　保持输入和输出率不变的线性累积。

**易错处**　重复计入同一笔投入或忽略时间单位会破坏守恒。过粗步长可造成虚假周期。

**怎样核验**　逐期核对存量变化与净流量，关掉反馈并与手算轨迹比较。

**怎样检查敏感性**　改变时滞、流失率和投入回报，寻找干预开始失效的位置。

**计算代价**　低到中。先在少数关键存量上复现方向，再考虑增加反馈环。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L115)

`system_dynamics(initial_capacity, visitors, reinvestment, conversion, decay, lag, dt=1.0, initial_pipeline=0.0)`

维护资金形成待投产能力 M，再流入服务容量 K。客流为每期需求率，超载持续期按期初容量算。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Maintenance affected capacity after [lag]. Under [policy], the system exceeded capacity for [duration].

[pysd.readthedocs.io · 1](https://pysd.readthedocs.io/en/master/)

[回到索引](#按方法查找)

## queue

### 排队与离散事件仿真

记录每个顾客何时到、哪台服务台最早空闲，就能计算等待时间和排队尾部。

**练习情境**　决策者只允许多开一个窗口，比较全天开放与只在高峰开放的效果。

**原理**　先到先服务时，开始时刻为到达时刻与最早空闲时刻的较大值。稳定的单台 M/M/1 有 E[Wq]=λ/[μ(μ−λ)]。

**前提**　模板采用先到先服务、同质并行服务台、无弃队。解析式另要求泊松到达、指数服务和 λ<μ。

**输入**　有序到达时刻、逐人服务时长、服务台数和统计区间。

**输出**　平均等待、等待分位数、完成时刻和各服务台负载。

1. 对齐到达与服务记录
2. 用小根堆维护空闲时间
3. 保存每人开始和结束时刻
4. 按峰谷时段汇总

**对照**　无排队下的服务时长，或满足假设时的解析排队模型。

**易错处**　开场空队可能低估长期等待。接近满负荷时均值很不稳定，要单列尾部和积压。

**怎样核验**　用三五人的小例子手算顺序，稳态下再用 Little 关系与模拟平均队长交叉核对。

**怎样检查敏感性**　调整高峰到达率、服务时长尾部和增开窗口时刻，比较 95 分位等待。

**计算代价**　中。N 人、c 台服务的事件表约需 O(N log(c+1))。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L143)

`queue(arrivals, service_times, servers)`

先到先服务、同质并行服务台。到达时刻非递减且初始时为空队。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The [percentile] waiting time fell from [before] to [after] when [capacity change] was introduced.

[simpy.readthedocs.io · 1](https://simpy.readthedocs.io/en/latest/) · [ocw.mit.edu · 2](https://ocw.mit.edu/courses/2-854-introduction-to-manufacturing-systems-fall-2016/927056a1af54772a587fd84ad4951e71_MIT2_854F16_Mm1Queue.pdf)

[回到索引](#按方法查找)

## lp

### 线性规划 LP

每单位资源的收益和消耗固定，直接决定连续数量，使总收益最大或总成本最低。

**练习情境**　给定工时和电量上限，为两条产线分配可连续使用的开机小时数。

**原理**　最小化 cᵀx，满足 Ax≤b、Ex=d 和上下界。最大化收益时可将目标取负后求最小值。

**前提**　量可以连续分割，单位成本固定，资源消耗能逐项相加。

**输入**　每种活动的单位成本、资源消耗矩阵、可用总量、上下界和等式条件。

**输出**　最优数量、目标值、资源余量和在线性局部条件下的边际价值。

1. 列变量单位和成本符号
2. 把至少约束乘 −1 转成上界
3. 求解并检查状态
4. 独立核算成本和约束余量

**对照**　按单位稀缺资源净收益从高到低填满的可行方案。

**易错处**　固定启动费、整数车次和规模经济会破坏线性条件。影子价格只在局部有效。

**怎样核验**　用两个变量的手算交点核对，检查非负、等式残差与所有松弛量。

**怎样检查敏感性**　分别增加瓶颈资源一个单位重解，核实边际价值与适用区间。

**计算代价**　低。大规模稀疏模型应存储稀疏矩阵并对数量级悬殊的单位做换算。

**本地函数**　[templates/optimization.py](templates/optimization.py#L39)

`lp(c, A_ub=None, b_ub=None, A_eq=None, b_eq=None, bounds=None)`

最小化 c·x。默认 x≥0。每个变量可给 [下界,上界]，null 表示无此界。

**英文句式**　用实际输出填空。未做的实验不要写入。

> At the optimum, [resource] was fully used. One additional [unit] reduced total cost by [amount] in the tested range.

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)

[回到索引](#按方法查找)

## milp

### 混合整数线性规划 MILP

有的量能分割，有的决策只能开或关。用整数变量把两类选择连起来。

**练习情境**　决定启用哪些仓库及各仓发货量，在满足需求的前提下最小化成本。

**原理**　在线性规划中令部分 xᵢ 为整数或二元。启动变量 z 与产量 q 通过 0≤q≤Uz 关联，U 来自实际容量。

**前提**　决策可用线性约束表达，整数变量确实代表不可拆分的行动。

**输入**　固定和可变费用、容量、逻辑条件、时间窗、变量上下界和可接受求解时限。

**输出**　可行配置、目标值、求解状态、最优界和相对差距。

1. 先写连续松弛与简单可行方案
2. 加入二元变量和紧上界
3. 限制时间并保存最优界
4. 独立检查每一项整数和业务约束

**对照**　连续松弛给最小化问题下界，可行贪心分配给上界。

**易错处**　四舍五入松弛解可能不可行。到达时限且有解只代表得到可行候选。

**怎样核验**　小规模穷举对照，重算所有容量、连接逻辑和目标。列明最优性差距。

**怎样检查敏感性**　更改需求、启动费用和预算，记录设施开启顺序的跳变。

**计算代价**　中到高。索引笛卡尔积容易膨胀，先排除不可能的组合。

**本地函数**　[templates/optimization.py](templates/optimization.py#L53)

`milp(c, integrality, A_ub=None, b_ub=None, A_eq=None, b_eq=None, bounds=None, time_limit=30.0, relative_gap=0.0)`

线性混合整数规划。integrality 的 0 表示连续、1 表示整数。二元变量另加 [0,1]。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The best feasible plan cost [value], with a solver bound of [bound] and a relative gap of [gap] at [time].

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) · [github.com · 2](https://github.com/google/or-tools)

[回到索引](#按方法查找)

## nonlinear

### 非线性约束优化

设计变量变化时，成本或效果可能弯曲并相互作用。用带约束的搜索寻找可行低点。

**练习情境**　在遮阳效果达到下限时选择构件深度与倾角，最小化材料用量。

**原理**　在 g(x)≥0、h(x)=0 和取值边界下最小化 f(x)。模板用多起点 SLSQP，比对不同局部解。

**前提**　目标与约束在附近足够光滑，目标变化能超过数值噪声。

**输入**　可重复的目标函数、约束函数、变量边界、多个可行初值和量纲。

**输出**　候选设计、目标值、最坏约束违反量和各起点的求解情况。

1. 缩放单位和约束
2. 构造可行初值
3. 多起点求解并核实残差
4. 低维时绘制等高线

**对照**　均匀网格中满足要求的最低成本点。

**易错处**　非凸情形可能存在多个局部极值。取整、不连续处罚或含噪仿真会使梯度估计失真。

**怎样核验**　用更细局部网格和不同初值复核，再与边界解比较。

**怎样检查敏感性**　改变设计容差和约束阈值，观察推荐尺寸、性能和成本变化。

**计算代价**　中。每次目标评估代价高时，先用粗网格排除明显低效区。

**本地函数**　[templates/optimization.py](templates/optimization.py#L85)

`nonlinear(Q, c, starts, bounds, A_ub=None, b_ub=None)`

多起点 SLSQP 最小化 0.5*xᵀQx+cᵀx。替换 objective、gradient 可扩展到其他光滑函数。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Across [n] starts, the lowest feasible cost was [value] at [design]. The largest constraint violation was [residual].

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html)

[回到索引](#按方法查找)

## multiobjective

### 多目标优化与帕累托前沿

如果省钱的方案更慢，就把各种可接受的折中列出来，让决策者看到再快一天的代价。

**练习情境**　列出不同运输方案的工期、总费用和排放，标明赶工一个月的额外代价。

**原理**　对最小化目标，若方案甲各项不差且至少一项更好，甲支配乙。保留不受支配点，或通过 ε 约束扫描前沿。

**前提**　目标反映真实取舍，候选使用相同边界和时间尺度。硬约束先筛选。

**输入**　一组可行方案、同口径的目标矩阵、目标方向和不可突破的底线。

**输出**　候选集上的非支配解、边际交换幅度和按偏好选择的理由。

1. 统一方向并剔除不可行项
2. 计算支配关系
3. 在稀疏区补充方案
4. 按预算或风险底线选代表点

**对照**　单独优化各目标得到两端参照。

**易错处**　有限候选只证明相对这批方案不被支配。简单加权和可能漏掉非凸前沿部分。

**怎样核验**　逐对复核所选点的支配关系，增加候选密度后比较前沿稳定性。

**怎样检查敏感性**　移动预算或偏好阈值，计算在哪个区间内首选方案不变。

**计算代价**　中。朴素筛选 N 个方案、M 个目标需 O(N²M)，大样本宜分批。

**本地函数**　[templates/optimization.py](templates/optimization.py#L122)

`multiobjective(values, directions)`

有限可行候选的非支配前沿。每列方向是 min 或 max，返回从 0 开始的行号。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Within the tested set, reducing [objective A] from [a] to [b] required at least [change] in [objective B].

[pymoo.org · 1](https://pymoo.org/) · [github.com · 2](https://github.com/jMetal/jMetalPy)

[回到索引](#按方法查找)

## heuristic

### 启发式搜索与 2-opt

从一条可走的巡回路线开始，每次尝试翻转一段访问顺序，保留会缩短路线的改动。

**练习情境**　巡检多个站点，在同一路网中比较原路线与调整访问顺序后的里程。

**原理**　2-opt 移去两条不相邻边再重接。对称距离下可只比较被替换边的总长，循环至没有可改进邻居。

**前提**　单车闭环、各点访问一次且没有时间窗。模板边差公式要求距离对称。

**输入**　非负对称距离矩阵、初始巡回顺序、起点与停止条件。

**输出**　覆盖全部地点的闭合路线、初末成本、改进次数和停止原因。

1. 按最近邻构建初解
2. 检查候选翻转是否降低成本
3. 接受改进直到局部稳定
4. 多起点检验

**对照**　固定起点的最近邻路线。

**易错处**　局部最优可能远离全局最优。单行道路与取送顺序约束会使简单翻转失效。

**怎样核验**　核验每个点只出现一次并返回起点，小图与穷举最优值比较。

**怎样检查敏感性**　更换初始路线、距离误差和迭代次数，报告最好值、中位值与耗时。

**计算代价**　中。每轮邻域扫描 O(n²)，重启次数需写清。

**本地函数**　[templates/optimization.py](templates/optimization.py#L138)

`heuristic(distance, start=0, initial_route=None, max_passes=1000)`

对称距离闭合巡回。若指定初始路径，请给不重复的 n 个节点并从 start 开始。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Starting from [initial route], 2-opt shortened the tour by [amount]. The best result across [n] starts was [value].

[developers.google.com · 1](https://developers.google.com/optimization/routing/tsp)

[回到索引](#按方法查找)

## dynamic_programming

### 动态规划与贝尔曼递推

先算最后一步还剩多少资源时该怎么用，再倒着推回今天。

**练习情境**　将有限维护额度分到各期，考虑剩余预算对下一期的约束。

**原理**　贝尔曼递推 Vₜ(s)=maxₐ{rₜ(s,a)+Vₜ₊₁(T(s,a))}。模板用整数预算在多个阶段分配投入。

**前提**　状态包含影响未来决策的信息，阶段收益可按给定方式合成，状态规模可控。

**输入**　阶段、离散状态、可行动作、转移函数、即时收益与终端条件。

**输出**　各状态最佳动作、初始总收益和回溯出的行动序列。

1. 明确一阶段和资源单位
2. 写终端价值
3. 从后向前比较可行动作
4. 从初始状态重放策略

**对照**　各阶段都选当期边际收益最高的贪心策略。

**易错处**　忽略终端库存价值、切换成本或上一期动作会破坏最优子结构。

**怎样核验**　用两三阶段小例穷举，沿重建策略重算总收益和预算。

**怎样检查敏感性**　减半资源网格或调整终端罚值，比较第一步行动是否稳定。

**计算代价**　中到高。阶段数乘状态数乘动作数决定成本，多维状态会迅速膨胀。

**本地函数**　[templates/optimization.py](templates/optimization.py#L182)

`dynamic_programming(rewards, budget)`

rewards[t,a] 为第 t 期用 a 个预算单位的收益。允许未花完预算，终端残值为 0。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The optimal first action for [state] was [action]. Replaying the policy used [amount] of the available budget.

[intro.quantecon.org · 1](https://intro.quantecon.org/short_path.html)

[回到索引](#按方法查找)

## shortest_path

### 最短路径与可达性

地图上每条边标注实际通行代价，从起点向外逐步确定最便宜的到达方式。

**练习情境**　一座桥停用后比较各居住区到医院的最短通行时间。

**原理**　对非负权有向图，用 Dijkstra 反复松弛 d(v)=min{d(v),d(u)+w(u,v)}，保存前驱恢复路径。

**前提**　路径代价可相加，出发时刻不会改变边权。负边权、时变网络需要更合适的算法。

**输入**　节点、有向边、非负权重、起终点和关闭边清单。

**输出**　路径序列、总成本及无可达路径标记。

1. 统一距离或时间单位
2. 区分单向和双向道路
3. 求解并标记断连
4. 改变封路条件重算

**对照**　当前实际路径或无封路时最短路径。

**易错处**　把车速直接作边权会偏向慢路。很多车辆同时走最短路还可能引发拥堵。

**怎样核验**　沿输出路径重加各边权，小图用全部简单路径核验。

**怎样检查敏感性**　逐条封闭关键边并提高高峰路段耗时，记录绕行倍数和不可达人口。

**计算代价**　低。单源堆实现常约 O((V+E) log V)，多起点时可按源复用结果。

**本地函数**　[templates/networks.py](templates/networks.py#L26)

`shortest_path(n, edges, source, target, directed=True, closed_edges=None)`

edges 每行 [u,v,成本]。可选封路清单每行 [u,v]。未连通返回 null。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Closing [edge] added [minutes] to the shortest route from [origin] to [destination], while [share] lost access.

[networkx.org · 1](https://networkx.org/documentation/stable/reference/algorithms/shortest_paths.html)

[回到索引](#按方法查找)

## flow

### 最小费用流与容量约束

同一批货可以分路走。每个中转点把收到的货发出去，任何道路都不能超载。

**练习情境**　把仓库物资经过转运点送到多个目的地，判断增容哪条线路能节省最多费用。

**原理**　最小化 Σ cᵢⱼ fᵢⱼ，各点满足流入−流出=净需求，且 0≤fᵢⱼ≤容量。

**前提**　模板采用单一货类、守恒运输和固定单位费用。供需总和为零。

**输入**　供应点负需求、消费点正需求、线路容量、整数单位成本和中转点。

**输出**　各线路流量、总费用、容量占用与不可行诊断。

1. 统一货量单位并平衡总需求
2. 添加有向线路
3. 计算最小费用流
4. 逐点核算守恒并找满载边

**对照**　可行的现有调拨计划，或忽略容量后的最低运输成本下界。

**易错处**　总供给够仍可能因局部瓶颈而不可达。分车启动费和交货时间窗不适合简单连续流。

**怎样核验**　复算每点净流量、每边容量和总费用，对瓶颈边增容后复验。

**怎样检查敏感性**　上调需求或中断关键线路，记录最小可行运力和增量成本。

**计算代价**　中。网络单纯形适合许多稀疏图，时间展开和多货类会显著增加规模。

**本地函数**　[templates/networks.py](templates/networks.py#L41)

`flow(demand, edges)`

demand 中负数是供应，正数是需求。edges 每行 [起点,终点,整数量上限,整数单位成本]。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The least-cost feasible flow used [share] of [link] capacity. Expanding that link by [amount] changed cost by [delta].

[developers.google.com · 1](https://developers.google.com/optimization/flow/mincostflow) · [networkx.org · 2](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.flow.network_simplex.html)

[回到索引](#按方法查找)

## facility

### 设施选址与 p-中位模型

从备选点里开固定数量的站，让需求加权后的总出行时间尽可能低。

**练习情境**　新增服务站时比较平均行程、最远行程和不同区域覆盖率。

**原理**　p-中位目标为 min Σᵢ wᵢ minⱼ∈S dᵢⱼ，|S|=p。小规模模板穷举站点组合并将需求指派给最近站。

**前提**　距离口径一致、站点无容量限制、每个需求点可由单站服务。

**输入**　需求点权重、需求点到备选站的距离矩阵、允许开启的站点数。

**输出**　开启站、逐需求点分配、加权平均距离和最差服务距离。

1. 建立路网距离矩阵
2. 先检查候选站可达性
3. 优化加权距离
4. 单列偏远地区最差耗时

**对照**　按需求量在最繁忙地点设站的简单方案。

**易错处**　平均最优可能牺牲偏远地区，硬性时间上限要作约束。容量有限时需显式分配变量。

**怎样核验**　核实每个需求点分配到已开站，比较新旧平均距离和上分位数。

**怎样检查敏感性**　改变 p、农村权重与道路中断情景，记录核心站点是否保留。

**计算代价**　小规模可穷举 C(m,p) 个组合。规模较大时改用整数规划或交换启发式。

**本地函数**　[templates/networks.py](templates/networks.py#L71)

`facility(distance, weights, p, max_combinations=200000)`

小规模无容量 p-中位，距离矩阵的行是需求点，列是候选设施。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Opening [p] facilities reduced demand-weighted travel time by [amount], but the longest trip remained [value].

[pysal.org · 1](https://pysal.org/spopt/stable/notebooks/p-median.html) · [github.com · 2](https://github.com/pysal/spopt)

[回到索引](#按方法查找)

## network

### 网络中心性与失效试验

一座桥是否关键，要看临时撤掉它后有多少人需要绕路或无法到达。

**练习情境**　城市枢纽停运后，用受影响居民和通行时间验证关键性排序。

**原理**　节点介数累计经过该点的最短路份额。失效试验在相同的剩余节点对上比较失效前后可达率和全局效率。

**前提**　路径权重代表阻力。模板评估无向网络，不计拥堵和主动改造。

**输入**　节点清单、边、正的通行成本、图方向及故障候选。

**输出**　中心性排序、删点前后可达率、平均倒距离和受影响节点对。

1. 检查孤点、方向和权重含义
2. 计算加权介数
3. 删除候选并重新求路
4. 与随机删点或低介数节点比较

**对照**　度数排序与无失效状态。

**易错处**　把客流量当路径距离会颠倒含义。只统计仍连通的路径会漏掉完全失联的损失。

**怎样核验**　用链形图和环形图确认失效表现，再用实际流量或替代线路佐证。

**怎样检查敏感性**　改用不同交通成本、同时关闭多点或修复关键边，比较排名稳定性。

**计算代价**　中到高。每个故障情景重算全点对路径很昂贵，可先筛候选节点。

**本地函数**　[templates/networks.py](templates/networks.py#L97)

`network(n, edges, remove=None)`

无向正权网络的介数和删点试验。在相同剩余节点对上比较，断连节点对的效率记 0。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Removing [node] disconnected [fraction] of surviving origin–destination pairs and reduced efficiency by [amount].

[networkx.org · 1](https://networkx.org/documentation/stable/reference/algorithms/centrality.html) · [github.com · 2](https://github.com/networkx/networkx)

[回到索引](#按方法查找)

## regression

### 多元线性回归

在其他已观测变量保持不变时，估算一个解释变量变化与平均结果之间的关系。

**练习情境**　从船龄、船长和地区变量估计二手帆船价格，比较各地区误差。

**原理**　普通最小二乘通过最小化 ∥y−Xβ∥² 拟合条件均值。模板加截距，用 HC3 标准误处理独立样本中的异方差。

**前提**　条件均值近似线性，特征无完全共线。独立假设不合适时改用分组或时序方法。

**输入**　训练特征矩阵、连续目标、独立评估特征及其观测值。

**输出**　系数、稳健标准误、预测、样本外 MAE 和均值基线误差。

1. 冻结评估集
2. 训练内编码并检查共线性
3. 拟合简单模型
4. 比较样本外误差和残差形状

**对照**　预测训练均值，若主要关心 MAE 也报告训练中位数。

**易错处**　高 R² 不代表能预测新对象。遗漏变量、反向关系和选择偏差会阻碍因果解释。

**怎样核验**　绘制残差对拟合值和时间图，检查高杠杆点，比较按组留出误差。

**怎样检查敏感性**　移除影响最大的样本或替换变量尺度，观察系数方向和预测误差。

**计算代价**　低。样本数应明显大于有效特征数，高维数据可用正则化并在训练内调参。

**本地函数**　[templates/statistics.py](templates/statistics.py#L34)

`regression(X, y, X_test, y_test)`

OLS 加截距，HC3 标准误。y_test 仅用于评估。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Holding [controls] fixed, a one-unit increase in [feature] was associated with [difference] in [outcome] on average.

[www.statsmodels.org · 1](https://www.statsmodels.org/stable/regression.html)

[回到索引](#按方法查找)

## glm

### 泊松回归与计数模型

对次数建模时，先区分每个对象拥有多少次机会，再比较单位机会下的事件率。

**练习情境**　以出赛机会校正不同代表团的奖牌计数，并单独核对奖牌总量。

**原理**　泊松回归假设 log E[Yᵢ|Xᵢ]=log Tᵢ+Xᵢβ，T 是暴露量。exp(βⱼ) 表示其他条件不变时的事件率比。

**前提**　给定协变量后事件率有意义，条件方差与均值接近时泊松方差较合适。

**输入**　非负整数次数、正暴露量、特征矩阵及留出样本。

**输出**　预测次数、事件率比、Pearson 离散度和样本外误差。

1. 核对机会数和零值含义
2. 把 log 暴露量作为 offset
3. 拟合并计算离散度
4. 与负二项或分层基线比较

**对照**　训练期总次数除以总暴露量，再乘各对象机会数。

**易错处**　奖牌总量受赛事约束，逐国独立预测之和可能不一致。大量结构零也会导致失配。

**怎样核验**　按届或地区留出，检查总量、零计数比例、分组误差和预测区间覆盖。

**怎样检查敏感性**　改变暴露量定义、移除高暴露对象并比较过度离散模型。

**计算代价**　低到中。稀有事件或大量虚拟变量可能导致估计不稳定。

**本地函数**　[templates/statistics.py](templates/statistics.py#L46)

`glm(X, y, exposure, X_test, y_test, exposure_test)`

泊松对数链接，暴露量传原始正数，函数内部由 statsmodels 取对数。

**英文句式**　用实际输出填空。未做的实验不要写入。

> After adjusting for [exposure], the estimated event rate ratio for [contrast] was [ratio], with [interval].

[www.statsmodels.org · 1](https://www.statsmodels.org/stable/glm.html)

[回到索引](#按方法查找)

## mixed_effects

### 混合效应与部分汇聚

每个队伍有自己的起点，数据少的队伍向总体平均值收缩，数据多的保留更多个性。

**练习情境**　分析多场比赛中的团队差异，区分同一支队伍内的变化和队伍间的差距。

**原理**　随机截距模型 yᵢⱼ=xᵢⱼᵀβ+bⱼ+εᵢⱼ，bⱼ 服从均值为零的正态分布。新群体使用总体固定效应作点预测。

**前提**　群体可近似看作来自同一总体，随机效应与进入模型的协变量关系合理。组数需足以估计方差。

**输入**　重复观察的连续目标、固定特征、群体 ID、评估样本及其 ID。

**输出**　固定系数、组间方差、组内相关比例、条件预测和未见群体标记。

1. 比较组内与组间变异
2. 先拟合随机截距
3. 区分预测已见组与新组
4. 分别报告两种验证误差

**对照**　忽略分组的合并回归及各组独立均值。

**易错处**　同一队员跨训练和测试会夸大新队伍表现。随机效应靠近零或拟合未收敛需报告。

**怎样核验**　核查收敛、奇异警告和组残差，整组留出与时间留出分开做。

**怎样检查敏感性**　更换分组层级，移除样本最多组，比较固定系数和新组误差。

**计算代价**　中。先从随机截距开始，随机斜率会显著增加数据需求。

**本地函数**　[templates/statistics.py](templates/statistics.py#L63)

`mixed_effects(X, y, groups, X_test, y_test, groups_test)`

随机截距模型。已见组加上估计个体偏移，未见组只使用固定效应。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Between-group variation accounted for [share] of residual variance under the random-intercept model.

[www.statsmodels.org · 1](https://www.statsmodels.org/stable/mixed_linear.html)

[回到索引](#按方法查找)

## tree

### 随机森林与非线性预测

大量树在不同样本和特征上学习分叉规则，再对结果取平均，适合存在阈值和交互的预测。

**练习情境**　预测不同设备工况下的时间消耗，找出哪些输入最能降低样本外误差。

**原理**　随机森林对重复抽样训练的树求平均。置换重要性衡量打乱单一特征后评估误差增加多少。

**前提**　评估样本与应用场景匹配，每片叶子有足够独立观察，主要任务为区间内预测。

**输入**　数值特征、连续目标、独立评估样本和随机种子。分类任务换用分类器与概率指标。

**输出**　预测、MAE、基线误差以及评估集上的置换重要性。

1. 按对象或时间划分
2. 仅在训练内补值和调参
3. 冻结模型后评估
4. 分析大误差组和特征相关性

**对照**　同一划分下的中位数和线性回归。

**易错处**　树模型通常难以外推训练范围。相关特征会分摊重要性，重要性不说明因果。

**怎样核验**　比较样本内外误差，按重要群体报告 MAE，冻结模型后再做置换。

**怎样检查敏感性**　改变叶节点最小样本数、随机种子和时间窗口，记录误差与重要性排名波动。

**计算代价**　中。成本随树数与样本量增加，置换重要性另需反复预测。

**本地函数**　[templates/statistics.py](templates/statistics.py#L92)

`tree(X, y, X_test, y_test, seed=42, trees=160, min_leaf=3, repeats=10)`

回归随机森林，返回评估集置换各列引起的 MAE 增量。评估集仅用于最终核验。

**英文句式**　用实际输出填空。未做的实验不要写入。

> On [held-out set], the forest achieved an MAE of [value] against [baseline]. Permuting [feature] increased MAE by [amount].

[scikit-learn.org · 1](https://scikit-learn.org/stable/modules/ensemble.html) · [scikit-learn.org · 2](https://scikit-learn.org/stable/common_pitfalls.html)

[回到索引](#按方法查找)

## clustering

### 聚类与分群诊断

把特征相近的对象放在一起，再用原始单位描述每组的共同特点。

**练习情境**　按城市能源结构、通勤和人口密度分组，比较各组适用的政策。

**原理**　K-means 最小化各点到所属中心的平方距离之和，标准化后各列尺度接近。

**前提**　欧氏距离能表示相似性，组形状近似紧凑，极端值不主导中心。

**输入**　对象×数值特征矩阵、候选组数、距离假设与随机种子。

**输出**　分组标签、原始尺度中心、簇大小和轮廓系数。

1. 去掉 ID 并处理重复指标
2. 标准化后比较多个 K
3. 多次初始化
4. 回到原始尺度解释各组与边缘对象

**对照**　不分群的总体分布，或已有业务分组。

**易错处**　高轮廓系数无法证明存在真实类别。强偏态、不同密度和孤立点会误导分组。

**怎样核验**　重复抽样后在共同样本上比较调整兰德指数，检查小簇是否仅由异常点构成。

**怎样检查敏感性**　切换标准化方式、特征子集与 K，确认重点对象是否频繁换组。

**计算代价**　低到中。轮廓计算涉及大量样本对，大数据可注明抽样评估。

**本地函数**　[templates/statistics.py](templates/statistics.py#L106)

`clustering(X, k, seed=42)`

K-means，每列标准化。返回原始特征尺度下的簇中心和标准化空间的轮廓系数。

**英文句式**　用实际输出填空。未做的实验不要写入。

> We identified [k] profiles under [scaling]. Across resamples, membership agreement was [metric].

[scikit-learn.org · 1](https://scikit-learn.org/stable/modules/clustering.html)

[回到索引](#按方法查找)

## pca

### 主成分分析 PCA

用少数几根互相垂直的新坐标轴，尽量保留原来多项指标的差异。

**练习情境**　将相关性很强的城市设施指标压缩后可视化，检验降维是否掩盖偏远区域。

**原理**　将中心化矩阵分解为 UΣVᵀ，V 的列给主方向，奇异值平方决定解释方差比例。

**前提**　主要结构近似线性，方差大小有实际含义。若用于预测，预处理和主方向必须在训练集拟合。

**输入**　对象×数值指标矩阵、标准化策略与保留维数。

**输出**　样本得分、主方向系数、解释方差比及重构误差。

1. 检查常量和量纲
2. 选择协方差或相关矩阵尺度
3. 画碎石图
4. 结合载荷和业务含义解释成分

**对照**　原始指标或每组高度相关变量保留一列。

**易错处**　高方差方向可能对目标无用。主轴符号可整体翻转，不能直接解读为好坏分数。

**怎样核验**　计算标准化尺度重构误差。下游预测另以留出误差判断维数。

**怎样检查敏感性**　改变保留维数和缩放方式，比较子空间、重构误差与下游指标。

**计算代价**　低到中。高维大矩阵可用截断或随机化奇异值分解。

**本地函数**　[templates/statistics.py](templates/statistics.py#L121)

`pca(X, components, X_test=None)`

在 X 拟合标准化与主方向。额外 X_test 只做变换和重构检查。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The first [k] components retained [share] of standardized variance. [Feature set] contributed most to the first axis.

[scikit-learn.org · 1](https://scikit-learn.org/stable/modules/decomposition.html)

[回到索引](#按方法查找)

## time_series

### 时间序列与滚动回测

模拟真实预测时点，每次只看过去，向后预测同样长的一段，与简单延续规则逐次比较。

**练习情境**　按周预测游客人数，比较提前一周和提前四周的误差差异。

**原理**　ARIMA 将差分后的序列写成滞后项和历史误差的线性组合。模板固定阶数，用扩展窗口滚动评估。

**前提**　差分后关系近似稳定，缺失和日历效应已妥善处理。未来外生变量需已知或明确情景。

**输入**　按等间隔排列的序列、最短训练长度、预测步数、预设阶数与基线周期。

**输出**　逐起点预测、分步和总体 MAE、朴素对照、最终预测及给定模型的预测区间。

1. 锁定预测时点与步长
2. 绘制趋势、周期和突变
3. 在内部窗口选阶
4. 固定后滚动评估并检查残差

**对照**　无周期时沿用末值，有周期时复用上一个周期同位置观测。

**易错处**　随机切分会泄漏未来。只有几届比赛时复杂阶数难以估准，区间也可能过窄。

**怎样核验**　比较各预测步长的 MAE、区间覆盖和残差相关性，注明重叠预测窗口。

**怎样检查敏感性**　更改起始年份、回测窗口和差分阶数，检查冲击年份是否主导结论。

**计算代价**　中。每个预测起点均重新拟合，先少量候选再扩展。

**本地函数**　[templates/forecast.py](templates/forecast.py#L11)

`time_series(series, initial_train, horizon=1, order=(1, 0, 0), period=1, level=0.95)`

扩展窗口回测固定阶 ARIMA。period 仅为朴素基线周期，模型本身不含季节项。

**英文句式**　用实际输出填空。未做的实验不要写入。

> At a horizon of [h], rolling-origin MAE was [value], compared with [baseline] for the seasonal naïve forecast.

[www.statsmodels.org · 1](https://www.statsmodels.org/stable/tsa.html) · [otexts.com · 2](https://otexts.com/fpp3/tscv.html) · [otexts.com · 3](https://otexts.com/fpp3/arima.html)

[回到索引](#按方法查找)

## state_space

### 状态空间与卡尔曼滤波

测量会抖动，真实状态也会变。先根据上一步估计今天，再用新测量纠正偏差。

**练习情境**　从有噪声的设备读数中估计真实能量，报告连续缺测时的不确定性增长。

**原理**　模板采用一维局部水平模型 xₜ=xₜ₋₁+wₜ，yₜ=xₜ+vₜ。卡尔曼增益按预测方差与测量方差分配权重。

**前提**　线性关系、独立零均值噪声和非负方差，正态假设用于标准高斯区间。模板按等长时间步推进。

**输入**　有序测量值、初始状态与方差、每步过程噪声方差 Q、测量噪声方差 R。

**输出**　一步预测、滤波状态、状态方差、创新及缺失时刻标记。

1. 由重复测量约束 R
2. 用训练窗口确定 Q
3. 逐步预测并更新
4. 缺失时仅预测

**对照**　上一次观测或固定窗口移动平均。

**易错处**　用整段数据平滑得到的历史状态含未来信息。潜在信号与测量误差也可能无法单独识别。

**怎样核验**　检查标准化创新的均值、方差和自相关，比较一步预测与朴素方法。

**怎样检查敏感性**　改变 Q/R 比值和初始方差，记录对突变的滞后和稳态波动。

**计算代价**　低。一维滤波计算随观测个数线性增长。

**本地函数**　[templates/forecast.py](templates/forecast.py#L48)

`state_space(observations, initial, initial_variance, Q, R)`

标量随机游走。先作一步预测，再按可用观测滤波。缺测用 null，方差随缺测增大。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The filter updated [state] using observations available through [time]. Its one-step prediction error was [metric].

[www.statsmodels.org · 1](https://www.statsmodels.org/stable/statespace.html)

[回到索引](#按方法查找)

## survival

### 生存分析与 Kaplan–Meier 估计

观察结束时仍未发生目标事件的对象也有信息，它们至少已持续到最后一次观察。

**练习情境**　估计设备在给定时长内保持正常工作的比例，把测试结束仍在工作的设备作为删失。

**原理**　Kaplan–Meier 乘积极限估计 S(t)=∏ₜᵢ≤ₜ(1−dᵢ/nᵢ)，其中 nᵢ 是事件发生前风险集大小。

**前提**　独立或给定分层后非信息性右删失，各对象进入时点可比。模板不处理延迟进入和竞争风险。

**输入**　统一起算点的观测时长、事件是否发生的标记和分组信息。

**输出**　阶梯生存曲线、各时间点风险集、事件数与可估计的中位时间。

1. 定义起算点与事件
2. 区分删失和已发生
3. 按时间合并同刻事件
4. 同时展示风险集和曲线

**对照**　无删失的完整样本经验分布作为特例核验。

**易错处**　删除删失样本会偏向早期事件。曲线没有降到 0.5 时中位数尚不可估。

**怎样核验**　检查生存概率单调不升，手算同刻事件与删失，尾部风险集太小时停止解读。

**怎样检查敏感性**　改变起算点、随访窗口和失访假设，比较关键时刻存活比例。

**计算代价**　低。排序后可线性累积事件数，分层时注意尾部样本量。

**本地函数**　[templates/forecast.py](templates/forecast.py#L73)

`survival(durations, events)`

Kaplan–Meier。1 为事件，0 为右删失。同一时刻先计事件，再移除删失。

**英文句式**　用实际输出填空。未做的实验不要写入。

> At [time], estimated survival was [share], with [n] units still at risk. The median was [estimate or unreached].

[www.statsmodels.org · 1](https://www.statsmodels.org/stable/duration.html) · [www.statsmodels.org · 2](https://www.statsmodels.org/stable/generated/statsmodels.duration.survfunc.SurvfuncRight.html)

[回到索引](#按方法查找)

## bayesian

### 贝叶斯更新与 Beta–二项模型

把对成功率已有的有限证据和新的成功、失败次数合起来，少量观测时保留较宽的不确定区间。

**练习情境**　少量试运行中观察到几次成功，预测下一批设备通过测试的数量范围。

**原理**　若 p~Beta(a,b)，n 次独立试验见 k 次成功，则后验为 Beta(a+k,b+n−k)。未来成功数服从 Beta–二项预测分布。

**前提**　给定 p 后观测独立且成功率稳定。先验依据与训练数据不能重复使用。

**输入**　成功次数、总试验次数、正先验参数、未来试验规模和区间水平。

**输出**　后验均值、等尾可信区间、未来成功数预测区间及超过阈值的后验概率。

1. 定义每次机会
2. 说明先验中心和等效样本大小
3. 观察计数后更新
4. 单独报告参数和未来计数

**对照**　样本成功率与弱信息先验更新。

**易错处**　用强先验填补缺失证据会主导结果。参数可信区间不能当作未来成功数区间。

**怎样核验**　用可手算案例核对后验参数，按新批次检查预测覆盖和概率校准。

**怎样检查敏感性**　比较 Beta(1,1)、Beta(0.5,0.5) 及有依据的历史先验。

**计算代价**　低。共轭更新可直接计算，异质群体可进一步建分层模型。

**本地函数**　[templates/forecast.py](templates/forecast.py#L87)

`bayesian(successes, trials, prior_a=1.0, prior_b=1.0, future_trials=10, level=0.95, threshold=0.5)`

Beta–二项共轭更新。区分潜在概率的可信区间与下一批成功数量的预测区间。

**英文句式**　用实际输出填空。未做的实验不要写入。

> With a Beta([a], [b]) prior and [k] successes in [n] trials, the posterior mean was [p] with a [level] credible interval of [range].

[allendowney.github.io · 1](https://allendowney.github.io/ThinkBayes2/chap02.html) · [github.com · 2](https://github.com/AllenDowney/ThinkBayes2)

[回到索引](#按方法查找)

## bootstrap

### Bootstrap 重抽样区间

把现有样本当作经验总体，按原采样单位反复有放回地抽取，观察统计量在样本之间如何波动。

**练习情境**　按整场比赛汇总两个模型的损失差，再对比赛级差值重抽样比较。

**原理**　从经验分布重复抽样，重算统计量 T*。模板给出百分位区间和自举标准误，配对数据共同抽行。

**前提**　抽样单位可交换且有足够独立信息。依赖数据需按整体群组或连续区块重抽。

**输入**　独立观察或完整抽样单元、目标统计量、重复次数、置信水平和种子。

**输出**　点估计、自举标准误和百分位区间。

1. 先确定抽样单位
2. 配对比较保留原配对
3. 重抽并重算完整统计过程
4. 检查区间端点随重复次数变化

**对照**　均值的解析标准误或独立重复样本。

**易错处**　把同一比赛内逐球记录当成独立样本会缩窄区间。极少样本、极值和偏态下百分位法可能覆盖不足。

**怎样核验**　对样本均值比较解析标准误，检查退化重抽样，必要时比较 BCa 或区块方法。

**怎样检查敏感性**　更换抽样单位、区块长度和随机种子，观察区间端点及是否跨零。

**计算代价**　中。复杂模型若需每次重新训练，成本随重复次数增加。

**本地函数**　[templates/forecast.py](templates/forecast.py#L119)

`bootstrap(values, paired=None, statistic='mean', repetitions=3000, level=0.95, seed=42)`

独立观察的百分位区间。有 paired 时统计逐行差 values−paired 的均值或中位数。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Resampling [unit] as intact pairs gave a [level] bootstrap interval of [range] for the mean loss difference.

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)

[回到索引](#按方法查找)

## causal

### 双重差分与因果识别

把实施政策前后的变化减去同期对照组的变化，尝试扣除两组共同经历的冲击。

**练习情境**　评估同一年推行补贴的一批地区与未实施地区的使用率变化差异。

**原理**　两期双重差分估计为 (处理后−处理前)−(对照后−对照前)。因果解释依赖未受处理时的平行趋势。

**前提**　共同处理时点，无预期反应和组间污染，反事实趋势平行，构成稳定。分批实施需另建队列设计。

**输入**　同口径处理组与对照组的前后观测、明确实施时点、可追溯的处理分配和多期历史。

**输出**　组别时点均值、差分估计、按独立单位重抽样的区间和识别限制。

1. 画多期干预前趋势
2. 调查同期政策与选择机制
3. 按独立单位计算前后变化
4. 做安慰剂与替代对照

**对照**　只看处理组前后差，列明未扣除的共同变化。

**易错处**　只有一个处理城市时，几千居民也不能当作几千次独立政策试验。两期数据本身无法检验平行趋势。

**怎样核验**　替换对照组或虚设更早政策时间，检查政策前差异趋势和实施单位聚类。

**怎样检查敏感性**　设定合理的趋势偏离范围，观察多大偏离会让效应改变符号。

**计算代价**　低到中。难点在可比性、独立处理单元和识别依据。

**本地函数**　[templates/forecast.py](templates/forecast.py#L133)

`causal(treated, control, repetitions=3000, level=0.95, seed=42)`

两期双重差分。每行一个独立实施单位的 [前,后]，在组内对完整单位重抽。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The treated group changed by [amount] more than the comparison group. A causal interpretation requires parallel untreated trends and no spillovers.

[matheusfacure.github.io · 1](https://matheusfacure.github.io/python-causality-handbook/13-Difference-in-Differences.html) · [github.com · 2](https://github.com/matheusfacure/python-causality-handbook)

[回到索引](#按方法查找)

## ahp

### 层次分析法 AHP

让决策者逐对回答“哪项更重要、重要多少”，再检查这些判断是否互相矛盾。

**练习情境**　比较决策者对成本、覆盖和公平的相对重视程度，分别展示多套偏好。

**原理**　构造正互反矩阵 A，以主特征向量归一化作权重。CI=(λmax−n)/(n−1)，CR=CI/RI。模板注明 RI 表和适用维度。

**前提**　比较对象同层且比例判断有意义。偏好来源明确，多利益方可分别报告。

**输入**　同一层级指标、可追溯的两两比较矩阵、随机一致性指数 RI 和决策者身份类别。

**输出**　归一化权重、主特征值、CI、可用时的 CR 和需复核的判断。

1. 先筛硬约束
2. 从真实判断构造互反矩阵
3. 计算权重和一致性
4. 回看矛盾判断并做替代偏好试验

**对照**　等权和各利益方独立的权重情景。

**易错处**　不要虚构专家打分。CR 较小只说明内部自洽，不保证偏好代表公众。

**怎样核验**　检验对角线、互反性和权重之和，已知比值矩阵应恢复原权重。常用 CR<0.1 仅作复核提示。

**怎样检查敏感性**　对重要比较值上下调整一个偏好等级，保持互反并比较排序。

**计算代价**　低。n 个指标需 n(n−1)/2 次比较，过多指标会增加判断负担。

**本地函数**　[templates/decision.py](templates/decision.py#L27)

`ahp(comparison, random_index=None)`

特征向量法。CR 用小数表示。默认 RI 取自 Asian Productivity Organization 报告表 1。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Pairwise judgments from [source] placed weight [w] on [criterion]. The consistency ratio was [CR] using [RI source].

[pymcdm.readthedocs.io · 1](https://pymcdm.readthedocs.io/en/master/modules/subjective_weights.html) · [www.apo-tokyo.org · 2](https://www.apo-tokyo.org/wp-content/uploads/2017/06/eReport-Assessing-Green-Business-in-Asia-final_15June2015.pdf#page=16)

[回到索引](#按方法查找)

## entropy

### 熵权法

一个指标在所有选项间几乎相同，就很难用它区分选项。熵权按这种区分能力分配权重。

**练习情境**　比较多个地区环境指标的分辨力，再让政策偏好独立决定是否采用这些权重。

**原理**　对非负同向列构造 pᵢⱼ=xᵢⱼ/Σᵢxᵢⱼ，eⱼ=−Σᵢpᵢⱼ ln(pᵢⱼ)/ln n，权重正比于 1−eⱼ。

**前提**　对象可比，指标离散程度对决策有参考价值。模板先按列极差同向化。

**输入**　至少两个对象的指标矩阵、效益或成本方向、可解释的非负转换。

**输出**　同向化矩阵、各指标信息熵、差异系数和归一化权重。

1. 统一口径与方向
2. 处理常量、零值和缺失
3. 计算 p 并令 0 ln 0=0
4. 与等权和偏好权重比较

**对照**　等权，另列只采用核心指标时的结果。

**易错处**　测量噪声和异常值也会带来高离散。权重不能直接代表社会重要性，同源指标可能重复计分。

**怎样核验**　常量列权重应为零，全部常量时停止。手算两列例并核对权重总和。

**怎样检查敏感性**　逐一删除极值对象并改变归一化方法，检查权重和最终排序变化。

**计算代价**　低。矩阵扫描 O(nm)，主要工作在口径与异常值确认。

**本地函数**　[templates/decision.py](templates/decision.py#L50)

`entropy(values, directions)`

极差同向化后的熵权。常量列权重置零，若全是常量则停止。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Dispersion-based weights emphasized [criterion]. Removing [outlier] changed its weight from [a] to [b].

[pymcdm.readthedocs.io · 1](https://pymcdm.readthedocs.io/en/master/modules/objective_weights.html)

[回到索引](#按方法查找)

## topsis

### TOPSIS 多指标排序

先定义每项指标的理想与最差水平，再看哪组方案既接近理想又远离最差。

**练习情境**　对通过预算筛选的三套公共交通方案比较通勤时间、公平和费用。

**原理**　向量归一化后乘权重，按指标方向选理想点和负理想点。贴近度 C=D⁻/(D⁺+D⁻)，越大越优。

**前提**　方案可比较，各项之间允许补偿，欧氏距离能反映取舍。底线不能被高分抵消。

**输入**　可行方案×指标矩阵、正负方向和非负权重。

**输出**　理想点、两种距离、相对贴近度和并列排名。

1. 先用硬约束过滤
2. 明确归一化方法和权重来源
3. 求正负理想距离
4. 检查并列与排名反转

**对照**　统一尺度后的等权加总，以及逐指标支配关系。

**易错处**　加入一个新方案可能改变参考点和原有名次。所有方案完全相同应列并列。

**怎样核验**　被完全支配方案不应单独领先。复核方向并与手算两方案结果对照。

**怎样检查敏感性**　改变权重、归一化方式和候选集合，记录首选保持率与翻转区间。

**计算代价**　低。候选很多时要提前界定真实可实施集合。

**本地函数**　[templates/decision.py](templates/decision.py#L65)

`topsis(values, weights, directions)`

向量归一化 TOPSIS。方向 min 为成本，max 为效益。相同距离的方案保留并列。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Among [n] feasible alternatives, [option] ranked first with closeness [score] and remained first under [weight range].

[pymcdm.readthedocs.io · 1](https://pymcdm.readthedocs.io/en/master/modules/american_school.html)

[回到索引](#按方法查找)

## fuzzy

### 模糊隶属度与分级评价

把“风险高低”之间的硬切线换成一条平滑过渡带，允许同一观测部分属于相邻等级。

**练习情境**　对照明强度和暴露时长给出低中高影响等级，保留等级过渡信息。

**原理**　为每项指标定义等级隶属度矩阵 R，模板使用相邻等级间分段线性插值，再用 B=wᵀR 聚合。

**前提**　锚点有依据且等级顺序一致。加权平均适用于允许部分补偿的软指标。

**输入**　转成风险越大数值越高的指标、各自低中高锚点、指标权重与等级含义。

**输出**　各项隶属度、综合等级向量、最大隶属等级和是否并列。

1. 确定硬性红线与软性分级
2. 按标准或观测定义锚点
3. 计算各级隶属度
4. 聚合后保留整个向量

**对照**　基于明确阈值的分段等级。

**易错处**　隶属度不等于事件概率。多个等级接近时只报最终标签会隐藏模糊性。

**怎样核验**　检查锚点、过渡区与边界外行为，和独立评级者或已知等级对照。

**怎样检查敏感性**　移动等级锚点、替换权重并观察最接近分界的对象。

**计算代价**　低。主要成本是为各锚点寻找有针对性的事实依据。

**本地函数**　[templates/decision.py](templates/decision.py#L81)

`fuzzy(values, anchors, weights)`

每个指标对应 [低,中,高] 三个递增锚点，外侧饱和。所有指标均统一为数值越大风险越高。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The aggregated memberships were [vector] for [levels]. The two largest entries differed by [gap], indicating [interpretation].

[pythonhosted.org · 1](https://pythonhosted.org/scikit-fuzzy/auto_examples/plot_tipping_problem_newapi.html) · [github.com · 2](https://github.com/scikit-fuzzy/scikit-fuzzy)

[回到索引](#按方法查找)

## game_theory

### 双矩阵博弈与纳什均衡

一方改变行动后，另一方也会重新选择。先找双方都没有单独改动动机的策略组合。

**练习情境**　两个区域分别选择是否投资共享基础设施，检验补贴能否形成双方投资的均衡。

**原理**　双矩阵博弈同时给出行、列玩家收益，纯策略纳什均衡是双方最佳响应的交点。严格混合解由双方无差异条件确定。

**前提**　双方同时决策、收益可信、各自最大化自身收益，混合解需要对随机策略有合理解释。

**输入**　双方可行动作、每对动作对应的双方收益、决策时序和信息结构。

**输出**　纯策略均衡清单、2×2 非退化时的内部混合策略概率和单边偏离收益。

1. 用证据定收益范围
2. 标出双方最佳响应
3. 求纯策略及适用时的混合解
4. 调整激励检查均衡变化

**对照**　不考虑对方反应的静态最优动作，以及联合总收益最大方案。

**易错处**　均衡可能不唯一，也可能没有纯策略均衡。先后行动或重复互动需要不同建模方式。

**怎样核验**　逐个偏离验证没有更高收益，混合解检查概率范围和期望收益相等。

**怎样检查敏感性**　改变补贴、成本和对方收益估计，标出最佳响应发生翻转的阈值。

**计算代价**　低。纯策略可扫矩阵，大型混合策略问题需专门算法。

**本地函数**　[templates/decision.py](templates/decision.py#L97)

`game_theory(row_payoff, col_payoff)`

同时行动双矩阵博弈。返回全部纯均衡与非退化 2×2 严格内部混合解。

**英文句式**　用实际输出填空。未做的实验不要写入。

> At [action pair], neither participant gained from a unilateral deviation. The equilibrium changed when [payment] crossed [threshold].

[nashpy.readthedocs.io · 1](https://nashpy.readthedocs.io/en/stable/)

[回到索引](#按方法查找)

## robust

### 有限情景鲁棒优化

同时面对几种可能的未来，挑一个即使最不利情景出现也能接受的方案。

**练习情境**　在运力不足、需求激增和设备延误三种情景下配置备用容量。

**原理**　有限情景中最小化 maxₛ L(x,s)。若关注错失机会，可改为最小化 maxₛ[L(x,s)−minᵧ L(y,s)]。

**前提**　所列情景共同覆盖关心的风险，行动先于情景揭晓。补救动作要单列。

**输入**　候选方案×情景损失矩阵、各情景可行性及不确定范围依据。

**输出**　最坏损失最小的方案、最坏遗憾最小的方案和各自触发情景。

1. 用相同口径核算各情景成本
2. 排除违反硬约束的方案
3. 同时比较最坏损失和遗憾
4. 报告为保底付出的常态成本

**对照**　在名义需求下成本最小的方案。

**易错处**　极端情景若不合理，会让模型过度保守。有限情景之外没有自动保证。

**怎样核验**　另设未用于选方案的压力情景并重新核算可行性和损失。

**怎样检查敏感性**　逐一删去极端情景，调宽参数区间，记录推荐何时翻转。

**计算代价**　低到高。有限表格可直接扫描，若要重新优化每个情景则取决于内部模型。

**本地函数**　[templates/optimization.py](templates/optimization.py#L204)

`robust(losses, feasible=None)`

行是决策，列是情景。仅比较所有情景均可行的方案，遗憾参照允许各情景单独选择。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The robust plan increased nominal cost by [amount] and limited the largest tested loss to [value] under [scenario].

[web.stanford.edu · 1](https://web.stanford.edu/class/ee364b/lectures/robust_notes.pdf)

[回到索引](#按方法查找)

## sensitivity

### 敏感性分析与参数筛选

逐个调整有依据的输入范围，看哪些参数会把结果或建议推向不同方向。

**练习情境**　估计设备寿命对容量与负载的敏感程度，并报告改变推荐策略所需的扰动。

**原理**　中心差分近似局部导数。基准输出与输入非零时可算弹性 (∂y/∂xᵢ)·xᵢ/y，另逐端点报告结果跨度。

**前提**　单因素变化时其他参数固定仍具含义。参数相关或强交互时需联合情景或全局方法。

**输入**　可重复计算函数、基准参数、可行上下界、差分步长和决策阈值。

**输出**　局部斜率、弹性、上下界情景结果、结论翻转提示和排序。

1. 确定各参数的来源范围
2. 检查基线和单位
3. 计算局部斜率与端点结果
4. 对高影响参数补做二维或全局试验

**对照**　原始基准情景及物理上可行的高低组合。

**易错处**　单因素方法会遗漏交互和内部极值。基准为零时弹性失去意义，离散动作宜报告跳变。

**怎样核验**　将差分步长减半重算，核对已知线性函数导数和单位，检查端点情景可行。

**怎样检查敏感性**　对关键参数采用多个基点、联合扰动或 SALib 的 Morris 和 Sobol 方法，注明独立性假设。

**计算代价**　低到高。单因素模板随参数数目线性增长，全局方差分解需更多模型调用。

**本地函数**　[templates/decision.py](templates/decision.py#L122)

`sensitivity(base, lower, upper, step_fraction=0.01, threshold=None, function=None)`

中心差分。默认计算电量/负载，也可在 Python 调用时传可调用对象 function(x)，不得传表达式。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Across the tested range of [parameter], [outcome] varied from [low] to [high]. The recommendation changed at [threshold].

[salib.readthedocs.io · 1](https://salib.readthedocs.io/en/latest/) · [salib.readthedocs.io · 2](https://salib.readthedocs.io/en/latest/user_guide/basics.html) · [github.com · 3](https://github.com/SALib/SALib)

[回到索引](#按方法查找)

## spatial

### 空间自相关与 Moran’s I

先定义谁是邻居，再问相邻区域是否比随机摆放时更相似。

**练习情境**　判断相邻城区的夜间照明强度在控制人口密度后是否仍然相近。

**原理**　令 z=x−均值，Moran’s I=(n/Σwᵢⱼ)·(zᵀWz)/(zᵀz)。打乱地区观测计算随机化参照分布。

**前提**　零假设下地区值可以交换，邻接定义在看结果前确定，地区尺度适合题意。

**输入**　按同一顺序排列的地区指标、零对角非负邻接权矩阵、置换次数与随机种子。

**输出**　全局 I、随机置换期望、双侧随机化 p 值和孤立区域提示。

1. 先把总量换成可比较的率并检查小分母
2. 定义接壤或距离权重
3. 处理孤立地区
4. 按原图置换观测

**对照**　对照随机置换及无空间项模型的残差。

**易错处**　全局相关无法定位具体热点。人口规模、边界划分或共同趋势都可能造成表面聚集。

**怎样核验**　比较原指标与控制趋势后残差的 I，检查地图顺序与矩阵行列完全一致。

**怎样检查敏感性**　替换接壤、距离带和近邻定义，改变聚合尺度并重复检验。

**计算代价**　中。稠密计算 K 次置换约 O(Kn²)，大图可换稀疏权重。

**本地函数**　[templates/networks.py](templates/networks.py#L129)

`spatial(values, weights, permutations=999, seed=42, row_standardize=True)`

全局 Moran’s I。双侧统计量为相对置换期望 −1/(n−1) 的绝对偏差。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Using [neighborhood rule], we obtained Moran’s I of [value] for [quantity] and a permutation p-value of [p].

[pysal.org · 1](https://pysal.org/esda/stable/user-guide/global_morans_i.html) · [github.com · 2](https://github.com/pysal/esda)

[回到索引](#按方法查找)

## simulation_optimization

### 仿真优化与策略筛选

先让各方案经历同一批随机冲击以公平比较，再用一批全新的情景确认入选方案。

**练习情境**　需求随机时比较多个备货水平，兼顾缺货罚款和剩余库存损失。

**原理**　样本平均近似以 N⁻¹ΣL(x,ξᵢ) 估计期望损失。同一情景下的逐对差值可减少比较噪声。

**前提**　行动不使用未来信息，复评情景独立于筛选样本。不同策略共享的随机因素含义一致。

**输入**　可行行动集合、带种子的情景生成器、损失函数、独立复评样本和对照方案。

**输出**　样本内候选、样本外均值、相对基线的配对差值与标准误。

1. 先定义策略和可行性
2. 用共同冲击筛选
3. 冻结入选策略
4. 换独立样本复评并计算配对差

**对照**　事先指定的现行策略，拥有与候选相同的情景和成本口径。

**易错处**　从许多策略里选最小样本均值会产生乐观偏差。反复查看复评集会削弱其独立性。

**怎样核验**　独立批次与基线比较，报告配对差标准误，检查是否其实难分高下。

**怎样检查敏感性**　扩大样本、替换需求分布和尾部成本，查看入选策略频率。

**计算代价**　中到高。通常为策略数乘情景数乘单次仿真成本。

**本地函数**　[templates/optimization.py](templates/optimization.py#L229)

`simulation_optimization(levels, demand_mean, demand_sd, underage_cost, overage_cost, baseline, n_train=1000, n_test=3000, seed=42)`

单期库存。各策略共享训练需求，选定后用新需求与指定基线比较。正差代表成本更高。

**英文句式**　用实际输出填空。未做的实验不要写入。

> After selection on [n] scenarios, the chosen policy changed mean loss by [difference] versus [baseline] on [m] fresh scenarios.

[informs-sim.org · 1](https://informs-sim.org/wsc14papers/includes/files/005.pdf) · [github.com · 2](https://github.com/simopt-admin/simopt)

[回到索引](#按方法查找)

## inverse

### 非线性最小二乘与参数反演

先写出参数如何生成观测，再倒过来寻找能解释实测曲线的一组参数。

**练习情境**　根据冷却曲线反推初始温差和衰减率，再预测达到舒适温度的时间。

**原理**　最小化 Σ[(f(tᵢ,θ)−yᵢ)/σᵢ]²。用残差雅可比矩阵的秩和奇异值诊断局部可辨识性。

**前提**　正向关系可信。加权时 σᵢ 描述测量尺度，相关误差另需白化或显式建模。

**输入**　测量时间、观测值、误差尺度、正向函数、带物理意义的参数边界和初值。

**输出**　估计参数、逐点残差、局部秩、边界命中与预测值。

1. 先检查参数能否分开识别
2. 按尺度缩放并给边界
3. 从多个初值拟合
4. 按独立工况验证

**对照**　固定一个难识别参数后的一参数模型。

**易错处**　算法收敛不保证唯一解。若模型只含 a×b，分别报告精确 a 与 b 会夸大信息量。

**怎样核验**　先用已知真值生成无噪声数据并回收，再检验外推和不同初值下的解。

**怎样检查敏感性**　改变权重、参数边界和误差模型，绘制固定一个参数后其余重拟合的损失曲线。

**计算代价**　中到高。若正向模型需要反复积分，应缓存固定输入并限制函数评估次数。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L165)

`inverse(time, observed, starts, lower, upper, sigma=None, ambient=0.0)`

拟合 y(t)=ambient+A exp(-k t)。starts 每行是 [A,k] 初值，sigma 是各观测标准差。

**英文句式**　用实际输出填空。未做的实验不要写入。

> We fitted [parameters] by weighted least squares. Multiple starts yielded [range], indicating [degree] of local identifiability.

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html)

[回到索引](#按方法查找)

## interpolation

### 保形三次插值 PCHIP

用相邻观测之间的局部形状补齐空格，减少普通高次曲线在拐点附近的过冲。

**练习情境**　按不规则时刻记录的温度补到统一时间轴，保留长停机段。

**原理**　PCHIP 在各区间拼接一阶导数连续的三次多项式，同号相邻割线采用受限斜率，局部极值处斜率可置零。

**前提**　观测之间可合理地连续变化。模板禁止边界外外推。

**输入**　严格递增且不重复的自变量、对应实测值、需要估算的区间内位置。

**输出**　插值结果、距两侧观测的间隔和缺失区段标记。

1. 核对重复时刻与断点
2. 屏蔽过长缺口或事件突变
3. 仅对内部空档插值
4. 保留原始和补值标记

**对照**　分段线性插值。

**易错处**　趋势预测若用未来观测补历史值会泄漏。补出的点不能增加独立样本量。

**怎样核验**　人工遮掉若干与真实缺失长度相似的连续片段，用 MAE 与线性方法对照。

**怎样检查敏感性**　扩大最大可补间距并切换线性方法，查看下游参数或名次是否改变。

**计算代价**　低。适用于一维内部空缺，空间缺测另选二维或地统计方法。

**本地函数**　[templates/dynamics.py](templates/dynamics.py#L194)

`interpolation(x, y, query, max_gap=None)`

PCHIP 内插。超过 max_gap 的整段内部查询标为 null，所有原观测点均保留。

**英文句式**　用实际输出填空。未做的实验不要写入。

> We interpolated gaps shorter than [duration] and retained a flag for each reconstructed value. Longer gaps remained missing.

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.PchipInterpolator.html)

[回到索引](#按方法查找)

## hypothesis

### 置换检验与零模型

在零假设成立时重新排列允许交换的标签，看看和实际差异一样极端的结果多常出现。

**练习情境**　比较随机分组试验中的等待时间差。比赛势头问题则须改为保留发球权等结构的零模型。

**原理**　模板对独立两组的均值差进行置换，以绝对差作为双侧统计量。随机抽取 B 次排列时用 (b+1)/(B+1)。

**前提**　给定零假设后标签可交换。相同均值但分布差异明显时要重新论证检验设计。

**输入**　两组可交换观测、事先明确的统计量、置换次数和种子。

**输出**　实测均值差、双侧随机化 p 值、置换次数和零分布分位数。

1. 先定义零机制和实际效应
2. 识别独立单位或区组
3. 仅在允许范围内打乱
4. 同时给效应量和区间

**对照**　由题意指定的无记忆、无处理或随机分配模型。

**易错处**　随意打乱有序数据会破坏时序结构。p 值不表示零假设为真的概率，重复筛选要考虑多重比较。

**怎样核验**　用小样本枚举全部合法排列对照，检查换种子后结论是否一致。

**怎样检查敏感性**　改变分层规则、效应统计量和置换次数，说明结论依赖哪些选择。

**计算代价**　低到中。最小可报告随机化 p 值受置换次数限制。

**本地函数**　[templates/forecast.py](templates/forecast.py#L149)

`hypothesis(group_a, group_b, permutations=4999, seed=42)`

条件可交换的两个独立组，均值差绝对值的双侧置换检验。

**英文句式**　用实际输出填空。未做的实验不要写入。

> Under [exchangeability scheme], [count] of [B] permutations produced an absolute difference at least as large as [observed].

[docs.scipy.org · 1](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html)

[回到索引](#按方法查找)

## ranking

### Bradley–Terry 两两胜负模型

对手实力不同，单看胜率可能误判强弱。用每一场对战直接估算双方能力差。

**练习情境**　比较对手强度不同的选手，评估赛程变化对估计排名的影响。

**原理**　Bradley–Terry 模型用 Pr(i 胜 j)=1/(1+exp(θⱼ−θᵢ))。模板对能力加 L2 惩罚并居中以稳定估计。

**前提**　比赛能表示为两两比较且无平局，能力在窗口内稳定。跨不连通分量的排序没有数据支持。

**输入**　选手数、每场胜者与负者编号、正则化强度和留出比赛。

**输出**　相对能力、排序、两两胜率、对战图连通性和样本外对数损失。

1. 建立对手图
2. 检查连通性、重复记录和时间顺序
3. 拟合能力差
4. 按时间验证胜率

**对照**　双方各半概率或经平滑的历史胜率。

**易错处**　团队合作、主场优势、规则变化与平局需要额外建模。名次表拆成大量配对会重复使用信息。

**怎样核验**　在未参与拟合的比赛上计算对数损失和校准曲线，比较不同赛程密度群体。

**怎样检查敏感性**　改变训练窗口和惩罚强度，按比赛或赛季重抽样评估名次波动。

**计算代价**　中。拟合可按比赛稀疏累计梯度，完整胜率矩阵需要 O(n²) 内存。

**本地函数**　[templates/statistics.py](templates/statistics.py#L143)

`ranking(n, matches, matches_test, penalty=1.0)`

Bradley–Terry。每行 [胜者编号,负者编号]，不处理平局。不同连通分量不作跨组能力比较。

**英文句式**　用实际输出填空。未做的实验不要写入。

> After accounting for opponents, [team] had an estimated win probability of [p] against [reference] over [period].

[choix.lum.li · 1](https://choix.lum.li/en/latest/)

[回到索引](#按方法查找)

## route

### 容量约束车辆路径 CVRP

把订单分给多辆车，每辆从同一仓库出发并返回，既不能超载也不能漏送。

**练习情境**　用有限车辆为多个站点配送物资，报告每车路线、载重和总成本。

**原理**　容量车辆路径要求每个客户恰好访问一次、各路线载重不超过 Q。模板用按需求递减装车后逐车最近邻排序构造可行上界。

**前提**　同一仓库、车辆同质、无时间窗、一次访问。每个客户的需求不超过单车容量。

**输入**　含仓库的距离矩阵、不可拆订单需求、车辆容量和可用车数。

**输出**　逐车访问序列、载重、总里程，或贪心装车失败提示。

1. 先算总需求下界所需车数
2. 按需求降序装车
3. 对各车构造路线
4. 逐客户核对恰好一次

**对照**　顺序装载后按输入顺序访问的可行路线。

**易错处**　贪心分箱失败无法证明全局不可行。只最小化里程可能出现车辆负担严重不均。

**怎样核验**　逐车检查首尾、载重和里程，再对极小实例枚举车辆分配或用独立求解器比对。

**怎样检查敏感性**　调整车辆数、容量和需求峰值，记录增派一辆车的实际收益。

**计算代价**　低到中。构造法便于先得到方案，大规模改进可进一步用 OR-Tools。

**本地函数**　[templates/networks.py](templates/networks.py#L156)

`route(distance, demand, capacity, vehicles)`

构造容量约束配送路线。0 为仓库，先用首次适应递减分箱，再用最近邻选访问顺序。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The constructed routes served [n] customers with [m] vehicles. The heaviest load was [load] against capacity [limit].

[developers.google.com · 1](https://developers.google.com/optimization/routing/cvrp)

[回到索引](#按方法查找)

## grey

### 灰色预测 GM(1,1) 与小样本基线

短序列若近似单调且相对增速平稳，可先累加压低波动，再拟合简洁的指数型趋势作为候选。

**练习情境**　对仅有数年稳定增长记录的设施规模做一步预测，检验是否优于不增长假设。

**原理**　构造累加序列 Xₖ 与背景值 zₖ=(Xₖ+Xₖ₋₁)/2，最小二乘拟合 xₖ+a zₖ=b。解 dX/dt+aX=b 后差分还原。

**前提**　短期指数形态有业务依据，未发生结构突变。样本少本身不足以支持模型。

**输入**　等间隔、正值、变化机制较稳定的一维序列以及短预测步数。

**输出**　参数 a、b，短期外推，滚动一步 MAE 与末值基线。

1. 核对间距与相对增速
2. 拟合累加关系并检查矩阵秩
3. 差分还原
4. 用滚动留出和末值对照

**对照**　末值延续或短期线性漂移。

**易错处**　累加会让拟合曲线显得平滑，外推可能放大微小偏差。周期、平台和符号反转时应换模型。

**怎样核验**　报告每个滚动起点误差。可评估起点很少时只作探索。与趋势基线比较。

**怎样检查敏感性**　改变起始点、末次观测和背景值权重，检查短期方向是否一致。

**计算代价**　低。参数接近零时使用数值稳定的指数差或线性极限。

**本地函数**　[templates/forecast.py](templates/forecast.py#L168)

`grey(series, horizon=1, background=0.5, min_train=4)`

等间隔正序列 GM(1,1)，用滚动一步误差对照末值基线。background 为后项权重。

**英文句式**　用实际输出填空。未做的实验不要写入。

> GM(1,1) was used as a short-horizon benchmark. Its one-step MAE over [n] origins was [value] versus [baseline].

[arxiv.org · 1](https://arxiv.org/pdf/2008.00522) · [cran.r-project.org · 2](https://cran.r-project.org/web/packages/GreyModel/GreyModel.pdf)

[回到索引](#按方法查找)

## logistic

### 逻辑回归与概率校准

把多个因素的线性组合压缩到 0 与 1 之间，输出一个可核验的事件概率。

**练习情境**　预测此前未获奖代表团首次拿到奖牌的概率，单独核对可用特征时点。

**原理**　log[p/(1−p)] = β₀+xᵀβ。模板在训练内标准化并拟合带 L2 正则项的逻辑回归。

**前提**　预测时特征已知，训练包含两类，数据代表应用人群。线性假设作用于对数胜算。

**输入**　二元目标、训练特征、独立评估样本和误判代价。

**输出**　事件概率、标准化尺度系数、Brier 分数、对数损失和训练发生率基线。

1. 冻结分组或时间切分
2. 训练内预处理
3. 比较概率与恒定发生率
4. 按代价定阈值并报告混淆情况

**对照**　对所有对象预测训练集发生率。

**易错处**　类别不平衡时准确率可能虚高。比值比不等于概率差，过采样后需要重查校准。

**怎样核验**　用留出集看 Brier 分数、对数损失和分箱可靠性，稀有事件另看精确率与召回率。

**怎样检查敏感性**　改变正则强度、分类阈值和预期发生率，单列各群体的错误代价。

**计算代价**　低。小样本事件稀少时减少变量并加强正则化。

**本地函数**　[templates/statistics.py](templates/statistics.py#L180)

`logistic(X, y, X_test, y_test, inverse_strength=1.0, bins=5)`

输出标签 1 的概率。训练内标准化，固定等宽概率箱仅用于校准核验。

**英文句式**　用实际输出填空。未做的实验不要写入。

> The model assigned [probability] to [event]. On [evaluation set], its Brier score was [score] versus [baseline].

[scikit-learn.org · 1](https://scikit-learn.org/stable/modules/linear_model.html) · [scikit-learn.org · 2](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) · [scikit-learn.org · 3](https://scikit-learn.org/stable/modules/calibration.html)

[回到索引](#按方法查找)
