# 建模参考资料怎么选

以下入口按用途筛选。软件原作者的文档用于核实接口，教材用于理解推导，个人训练仓库只用于比较拆题方法。阅读仓库前查看许可和依赖，引用具体成果时记录版本、页面或提交号。这里只有链接与原创学习任务，未导入外部仓库代码。

## 先核对题面

- [COMAP 竞赛说明](https://contest.comap.com/undergraduate/contests/mcm/instructions.html)给出当届参赛、提交和工具披露规则。具体赛题可能另有数据限制。例如 [2025 C](https://www.contest.comap.org/undergraduate/contests/mcm/contests/2025/problems/2025_MCM_Problem_C.pdf) 限制建模分析使用的数据来源。
- [官方讲座第 13 页](https://www.comap.com/images/blog/MCM-ICM_InfoSession_1-2026.pdf#page=13)概括近年 A–F 的常见方向。[2015 年目录](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2015/problems/)与[2023 年目录](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2023/problems/)说明年份间的题号并非固定。2023 Y 是二手帆船，Z 是奥运会未来，两题都要从题干动词判断方法。
- 横向练习时可选[2024 原题](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/problems/)、[2025 原题](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/problems/)和[2026 原题](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html)。先写下“数据、输出、基线和失败判据”，再打开经验资料。

## GitHub 与配套教材

| 方向 | 高价值入口 | 推荐练习与边界 |
|---|---|---|
| 连续机理 | [AllenDowney / ModSimPy](https://github.com/AllenDowney/ModSimPy) | 先画状态变量与单位，再复现两种时间步的轨迹差。教材讲建模思考，赛题参数仍需另找证据。 |
| 随机更新 | [AllenDowney / ThinkBayes2](https://github.com/AllenDowney/ThinkBayes2) · [贝叶斯定理章节](https://allendowney.github.io/ThinkBayes2/chap02.html) | 把一次条件概率更新手算出来，再对比不同先验。分清参数不确定性与未来观测的不确定性。 |
| 离散状态 | [QuantEcon 有限马尔可夫链](https://python.quantecon.org/finite_markov.html) · [最短路与递推](https://intro.quantecon.org/short_path.html) | 对两状态链和四节点图手算，再验证矩阵与边方向。 |
| 个体互动 | [mesa / mesa](https://github.com/mesa/mesa) · [文档](https://mesa.readthedocs.io/stable/) | 构造相同采纳比例、不同初始位置的对照。先检查个体规则，再解释群体现象。 |
| 离散事件 | [SimPy](https://simpy.readthedocs.io/en/latest/) · [MIT 单服务台排队课件](https://ocw.mit.edu/courses/2-854-introduction-to-manufacturing-systems-fall-2016/927056a1af54772a587fd84ad4951e71_MIT2_854F16_Mm1Queue.pdf) | 对照先到先服务的手算等待时间与仿真。解析公式依赖到达和服务假设。 |
| 路线与排班 | [google / or-tools](https://github.com/google/or-tools) · [车辆容量实例](https://developers.google.com/optimization/routing/cvrp) | 从容量开始逐个加入时间窗、禁行和班次。每次重放路线检查约束。 |
| 规划建模 | [Gurobi / modeling-examples](https://github.com/Gurobi/modeling-examples) · [cvxpy / cvxpy](https://github.com/cvxpy/cvxpy) | 学变量、连接条件和约束结构。Gurobi 完整求解可能依赖相应许可，本库基础示例使用 SciPy。 |
| 多目标 | [jMetal / jMetalPy](https://github.com/jMetal/jMetalPy) · [pymoo](https://pymoo.org/) | 先用小规模枚举核对 Pareto 支配关系，再比较随机算法的种子、预算和稳定性。 |
| 仿真优化 | [simopt-admin / simopt](https://github.com/simopt-admin/simopt) · [教程](https://informs-sim.org/wsc14papers/includes/files/005.pdf) | 固定计算预算筛选策略，换独立随机情景检验。不要把筛选时得到的最低样本均值当作真实期望。 |
| 图论 | [networkx / networkx](https://github.com/networkx/networkx) · [最小费用流](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.flow.network_simplex.html) | 先读净需求正负号约定。比较最短路、总流量、删点损失三种互不等价的目标。 |
| 空间决策 | [pysal / spopt](https://github.com/pysal/spopt) · [pysal / esda](https://github.com/pysal/esda) | 设站看 p-中位示例，地理聚集看 Moran’s I。邻接定义与地理单元必须对齐。 |
| 数据工程 | [wesm / pydata-book](https://github.com/wesm/pydata-book) | 复现分组、时间索引、宽长表转换。连接前后核查行数和唯一键，避免多对多重复。 |
| 回归推断 | [statsmodels / statsmodels](https://github.com/statsmodels/statsmodels) · [GLM](https://www.statsmodels.org/stable/glm.html) | 对比原始次数与使用暴露量校正后的事件率。聚类相关、过度离散和大量零值需另作诊断。 |
| 预测验证 | [scikit-learn / scikit-learn](https://github.com/scikit-learn/scikit-learn) · [常见陷阱](https://scikit-learn.org/stable/common_pitfalls.html) | 将编码、补值和缩放放到各训练折，比较随机拆行与按组拆分之间的误差差异。 |
| 时间序列 | [Forecasting: Principles and Practice](https://otexts.com/fpp3/tscv.html) · [ARIMA](https://otexts.com/fpp3/arima.html) | 与季节朴素法作相同步长的滚动比较。先给基线赢的例子，检查复杂度是否值得。 |
| 政策与因果 | [matheusfacure / python-causality-handbook](https://github.com/matheusfacure/python-causality-handbook) · [双重差分](https://matheusfacure.github.io/python-causality-handbook/13-Difference-in-Differences.html) | 画干预前趋势并试安慰剂日期，明确独立实施单位。分批实施不可照搬两期模板。 |
| 全局敏感性 | [SALib / SALib](https://github.com/SALib/SALib) · [基础教程](https://salib.readthedocs.io/en/latest/user_guide/basics.html) | 在单因素测试后检查交互。Sobol 与 Morris 的采样设计、结果解释和评估次数不同。 |
| 模糊决策 | [scikit-fuzzy / scikit-fuzzy](https://github.com/scikit-fuzzy/scikit-fuzzy) · [控制规则示例](https://pythonhosted.org/scikit-fuzzy/auto_examples/plot_tipping_problem_newapi.html) | 用有来源的锚点画隶属曲线。模糊控制规则与本地的加权分级模板用途不同。 |
| 偏好与评价 | [PyMCDM 主观权重](https://pymcdm.readthedocs.io/en/master/modules/subjective_weights.html) · [客观权重](https://pymcdm.readthedocs.io/en/master/modules/objective_weights.html) · [AHP 的 RI 表](https://www.apo-tokyo.org/wp-content/uploads/2017/06/eReport-Assessing-Green-Business-in-Asia-final_15June2015.pdf#page=16) | 比较利益方权重、离散度权重和等权结果。用偏好区间替代没有调查依据的专家判断。 |

## 比赛个人仓库的正确用法

- [TinderZ / MathModelingTraining](https://github.com/TinderZ/MathModelingTraining)列出 2020 年美赛 D 题足球训练，可用来比较传球网络的节点和边定义。先独立建立一个只用传球次数的基线，再核对不同解法为什么选择加权指标。
- [Juccy-12 / MathModelHub](https://github.com/Juccy-12/MathModelHub)可作备赛目录组织和模板收集的对照。具体提交限制应回到当届官方规则核实。
- [hyperbl / mathematical-modeling-collection](https://github.com/hyperbl/mathematical-modeling-collection)可作中文术语和常见题型的检索起点。公式、数据和求解精度应再以权威资料及自测为准。

以上个人仓库未在本机逐项执行，也未将其获奖声称作为质量依据。本机的 45 个模板与四道练习均独立编写和测试。
