'use strict';
const knowledge=(()=>{
// Rows are authored decisions, not a similarity score. The direction of a link matters.
// id, short name, two recommended plots | target, observable condition, justification
const rows=String.raw`
#回归与拟合 statsmodels
regression 多元线性回归 residual parity|ridge 解释变量高度相关 同一组数据能拟合出差异很大的系数时，给系数长度加罚，先看留出误差能否稳定。|wls 各行观测精度不同 若能估计每组误差方差，让精度高的观测在拟合时占更大权重。|random_forest 线性残差仍有规律 怀疑阈值或交互作用时，固定同一批验证对象，比较树模型能否减少样本外误差。
ols 一元最小二乘 scatter residual|regression 想控制其他条件 把可能同时改变横纵坐标的因素也写进设计矩阵，解释固定其他列后的变化。|curve_fit 散点呈明显弯曲 若理论给出了曲线形状，保留平方损失，改为估计曲线里的参数。|bootstrap 斜率有多稳定 按独立观测单位重抽样并重新拟合，观察斜率区间和反向的频率。
wls 加权最小二乘 residual interval|regression 先建立未加权基准 保留同一划分，比较加权前后在原始响应单位上的误差。|mixed_effects 同一对象多次测量 权重能区分精度，却不能消除组内相关。另设共享的组偏移。|glm 波动随计数均值改变 若响应是次数，从计数分布推导方差和权重，避免拟合出负的预期次数。
ridge 岭回归 correlation learning|lasso 还需要减少变量数 改用绝对值惩罚使部分系数恰好为零，同时验证共线变量的入选稳定性。|pca 想看压缩了什么 把相关列旋转到正交方向，结合各方向的方差解释岭回归的收缩程度。|regression 收缩值得吗 以相同的变量和划分拟合无惩罚模型，比较系数波动和留出误差。
lasso Lasso回归 bar learning|ridge 相关特征轮流入选 若更关心预测稳定性，保留全部列并连续收缩，比较同一验证集表现。|bootstrap 想知道选择是否可靠 每次重抽后重新标准化、选惩罚和训练，统计各变量的入选比例。|regression 需要解释筛选后的关系 用独立数据估计筛选后模型，避免把筛选数据上的普通显著性检验当成独立证据。
glm 广义线性模型 residual parity|logistic 响应只有两种结果 把目标改成事件概率，用对数几率连接保持预测在合法范围。|mixed_effects 同组记录共享偏差 先看共享随机效应如何表示组内相关。计数响应需相应的广义混合模型。|wls 想看每轮如何求解 在当前均值附近线性化，把工作响应与权重送入加权最小二乘。
mixed_effects 混合效应 interval violin|regression 不同群体能共用系数吗 将不含组偏移的共同回归作参照，整组留出检查泛化误差。|bayesian 小组数据特别少 用层级先验表达组间共享的信息，报告各组收缩后仍有多大不确定性。|bootstrap 想保留组内相关 按独立群组整组重抽，避免把同一对象的多条记录当成独立证据。
curve_fit 非线性曲线拟合 scatter residual|inverse 参数之间可以互相抵消 检查灵敏度矩阵能否区分各项参数，明确哪些方向需要额外观测。|ols 非线性形式值得吗 先用一条直线解释同一响应，再比较两者在留出区间里的误差和残差弯曲。|nonlinear 参数受物理规律限制 将边界与守恒关系带入约束求解，避免拟合很好但无法解释的参数值。
inverse 参数反演 contour parity|curve_fit 先求一个局部更新 将正向模型按参数展开，利用残差与雅可比计算下一步。|sensitivity 哪些参数很难反推 改动单个参数，检查观测的变化是否能超过测量噪声。|bayesian 多组参数都能解释数据 结合先验和观测误差模型给出参数的联合分布，检查是否仍有强相关或多峰。
#预测与信号 statsmodels
time_series 时间序列回测 rolling fan|arima 差分后仍有自相关 从历史增量和预测误差寻找可重复结构，再用滚动预测验证。|ets 水平和季节缓慢改变 每次用新误差修正水平、趋势与季节量，检查多步误差。|prophet 节假日造成额外跳动 将已知日历事件与周期波形分开建模，确保预测时已有事件信息。
arima ARIMA acf fan|time_series 模型阶数怎么选 不同阶数在同一批历史起点做多步预测，分别比较各步误差。|ets 季节振幅随时间变化 让季节状态随新观测更新，在同一预测窗口比较两者。|lstm 线性结构难以捕捉长依赖 当历史样本足够长时再试门控记忆，对照同一组时间外样本。
ets 指数平滑 line band|grey 只有很短的非负序列 若增长方向相对稳定，可用等比外推作小样本参照，再比较样本外误差。|prophet 固定日期有特殊影响 用节日指示变量分开估计一次性冲击和通常的季节变化。|time_series 远期趋势是否可信 按实际提前量回测并与上一周期的同一时刻比较。
prophet 趋势与日历预测 calendar line|ets 日历信息不足 将趋势与季节自动更新的模型作为基准，看日历效应能否带来增益。|time_series 转折点会不会贴合过度 在各个历史预测日只使用当时已知的数据，重新选择转折和惩罚。|arima 仍有短期连续偏差 检查预测残差的自相关，先验证短期误差是否有可预测的滞后结构。
grey 灰色预测GM(1,1) line parity|ets 等比增长假设失效 观察到持续转向时，允许水平或趋势按新误差逐期调整。|time_series 数据很少怎么评估 尽量保留多个真实历史起点，对照沿用上一期的朴素预测。|sensitivity 首期读数影响很大 改变起始期或背景值设定，记录长期外推的方向是否改变。
state_space 状态空间 line band|kalman 演化和观测都是线性的 在高斯噪声假设下用均值和协方差递推，免去逐期计算完整密度。|markov 隐状态只有几个类别 用转移矩阵代替连续积分，还需补上各状态产生读数的概率。|ode 状态按物理定律变化 先求相邻观测时刻间的动力学推进，再加入过程扰动和测量误差。
kalman 卡尔曼滤波 band residual|state_space 为什么区分两种噪声 分开描述真实状态变化和测量误差，就能解释预测与更新两次传播。|sensitivity 滤波结果对噪声设定敏感 分别改变过程和观测协方差，看跟踪滞后与预测误差如何权衡。|time_series 需要提前多期预测 从每个历史时刻连续预测多步，验证期内禁止用未来读数提前更新。
interpolation 保形插值PCHIP line scatter|cubic_spline 还要求二阶导数连续 改为联立求节点曲率，同时检查拐角附近是否越过观测范围。|smoothing_spline 观测带有测量噪声 允许曲线不穿过每个点，减少把测量误差解释成方向反转。|curve_fit 需要预测区间之外 先从机理确定合理的曲线形状，别把插值段的末端斜率无限延长。
cubic_spline 三次样条 line scatter|interpolation 两点之间出现虚假峰值 改为根据局部升降选择切线，优先保留原始区间的单调性。|smoothing_spline 每个读数都有噪声 不强制穿点，用拟合误差与弯曲程度共同决定曲线。|sensitivity 端点斜率缺少依据 改用几种可解释的边界条件，比较两端预测和导数的偏差。
smoothing_spline 平滑样条 line residual|cubic_spline 想知道平滑来自哪里 先看穿点曲线的二阶导数怎样连续，再理解曲率惩罚。|interpolation 观测准确且必须保形 若读数本身就是标定值，改用能逐点通过且限制过冲的插值。|gpr 还要给区间 通过核函数和噪声模型量化预测不确定性，验证未观测区间的覆盖率。
gpr 高斯过程回归 band contour|bayesian 为什么观测能缩小方差 从条件分布理解已有数据如何修正新点的均值与不确定性。|bayes_opt 下一次实测成本很高 综合低预测成本与尚未探索区域的不确定性，选择下一次采样位置。|smoothing_spline 核选择缺少依据 对一维平滑任务，先与按曲率控制复杂度的基准比较留出误差。
#分类与机器学习 scikit-learn
logistic 逻辑回归 calibration roc|glm 为什么不用普通直线 从条件均值与连接函数看，概率边界怎样约束回归形式。|random_forest 怀疑存在非线性分界 比较同一测试集上的分类与校准，确认更灵活的分界是否值得。|survival 不同个体的跟踪时间不等 观察结束时尚未发生不代表永远不发生。保留随访时长与删失标记。
tree 决策树原理 art-branch confusion|random_forest 一换样本分裂点就变 让不同样本和候选特征生成多棵树，通过平均减少单树波动。|xgboost 许多叶子仍有系统误差 新增一棵树专门降低现有损失，再用独立验证决定何时停。|logistic 只需简单可解释的分类 用相同划分和代价阈值对照，评估分叉规则究竟带来了多少额外收益。
random_forest 随机森林 shap learning|tree 每棵树怎样做判断 看特征与阈值如何降低节点内的混杂程度，再理解随机选列的作用。|xgboost 多棵树一起犯同一类错 尝试顺序修正已有分数，在相同验证数据上比较提升与平均。|regression 需要趋势外推 森林叶子的平均值限制了外推范围，先用有依据的线性趋势建立参照。
xgboost XGBoost learning shap|tree 怎样决定分裂 从单树的损失下降量入手，再对照梯度、曲率和新增叶子代价。|random_forest 逐轮修正是否值得 在相同训练预算内对比并行平均与顺序提升的留出误差。|bayes_opt 超参数组合太多 将训练验证代价作为昂贵目标，用采集函数决定下一组设置。
knn K近邻 clusters confusion|pca 无关维度干扰距离 在训练集内提取主方向，验证降维后近邻标签是否更稳定。|svm 邻域边界易受噪声影响 改用整体分类间隔约束边界，在同样的尺度处理下比较。|dbscan 邻居离查询点太远 检查附近是否存在足够稠密的样本，把稀疏区的预测单独标注。
svm 支持向量机 scatter pr|logistic 需要给出事件概率 最大间隔分数不能直接当概率，比较概率基准或单独校准。|knn 分类边界非常局部 用邻域投票对照核分界，查看误差是否集中在孤立点附近。|bayes_opt 核宽度与惩罚一起变化 用内层验证误差选择参数组合，外层测试只用于最终评估。
naive_bayes 朴素贝叶斯 confusion calibration|bayesian 分类公式如何反推后验 用先验乘条件证据并归一化，区分类别概率与观测似然。|logistic 多列信息高度重叠 避免独立性近似把相关证据重复相乘，对照直接估计后验几率的方法。|tree 类别由特征组合决定 允许下一层的划分取决于前一层结果，检查交互能否补充分类证据。
mlp 多层感知机 neural learning|logistic 输出层为何能表示概率 从二分类得分到对数几率，理解隐藏层输出如何变成合法概率。|lstm 输入有明确时间顺序 加入可传递的记忆和门控，验证是否优于同样长度的固定窗口。|xgboost 数据是结构化表格 树模型也能表示非线性交互，比较相同评估集上的误差与训练成本。
lstm 长短期记忆网络 neural rolling|mlp 关掉记忆还能预测吗 用相同长度的窗口作为普通输入，检查时序记忆是否真正提供改善。|arima 历史数据有限 先检验线性滞后能解释多少，避免用大量参数记住少量片段。|time_series 窗口互相重叠 按目标揭晓的时间划分，避免验证答案泄漏到其他训练窗口。
pca 主成分分析 correlation clusters|clustering 压缩后仍有明显群体 用相同尺度比较投影前后的分群稳定性，避免只凭二维图判断。|ridge 主要目的是预测 方差大的方向未必最有预测力。保留各方向并收缩，用留出误差比较。|critic 想得到原指标权重 载荷符号与方差贡献不能直接代表偏好，按差异和冲突程度另做赋权。
clustering 层次聚类与诊断 tree clusters|kmeans 已知道大致分几类 用相同尺度下的中心距离反复分配，对照层次树的切割结果。|dbscan 组团弯曲且有离群点 用核心点连通识别形状不规则的群体，并单列稀疏噪声。|pca 想观察分组边界 在低维投影上标记原分组，再回到完整距离核查边界对象。
kmeans K均值 clusters scatter|clustering 很难决定组数 观察层次合并代价与轮廓系数，检验不同组数下的稳定性。|dbscan 每个点都必须归组吗 若存在孤立异常和非球形群组，试用能保留噪声标签的密度方法。|pca 多个维度高度相关 先检查标准化与主要方差方向，避免多次计入相似指标的距离。
dbscan 密度聚类 clusters scatter|knn 半径缺乏依据 观察第一个满足人数门槛的近邻距离，找由密集向稀疏过渡的位置。|kmeans 所有点都要分配到固定组 当组形大致紧凑且需要代表中心时，改用固定数量的中心。|clustering 有些组密有些组稀 单一半径可能丢失稀疏群体。比较多个层次下成员是否始终相邻。
#仿真与动力学 simpy
ode 常微分方程 line art-mechanism|pde 同时关心位置与时间 加入相邻空间单元间的通量，分别说明初始分布和边界。|inverse 变化率的参数未知 比较轨迹预测与实测值，用参数反演寻找能同时解释观测的取值。|system_dynamics 反馈关系不容易说清 画出存量、流量和信息延迟，再把各条收支关系写回变化率。
pde 偏微分方程 heatmap stream|ode 空间已离散 每个网格单元的净通量给出变化率，将所有节点联立推进。|inverse 扩散系数未知 用多个位置的读数反推系数，保留独立测点验证传播速度。|sensitivity 网格会改变结论吗 同时缩短时间步和空间间距，比较峰值位置与守恒误差。
markov 马尔可夫链 markov heatmap|state_space 只能看到有噪声的读数 加入观测规则，结合前一状态的分布和新读数更新当前判断。|dynamic_programming 可以干预状态转移 给每种行动指定转移概率和代价，按剩余期数选择低成本动作。|monte_carlo 关心整条路径的结果 按当前行的转移概率逐步抽取，统计首次到达或累计损失。
agent_based 多智能体仿真 art-mechanism network|network 个体只看见部分邻居 用实际连接规定信息和接触范围，改变关键节点检查扩散结果。|monte_carlo 每次仿真结局都不同 用独立种子重复整次仿真，按运行而非个体估计波动。|system_dynamics 能否用总量代替个体 用同样的流入流出建立汇总模型，对比局部互动造成的差异。
system_dynamics 系统动力学 art-feedback stack|ode 想求反馈系统轨迹 把每个存量的净增速作为一条方程，从初值同步推进。|agent_based 总量掩盖了个体差异 给不同群体独立的行为规则与接触网络，检查平均化带来的偏差。|sensitivity 哪个反馈最关键 改变反应延迟和反馈强度，观察峰值与恢复时间是否大幅移动。
queue 离散事件排队 ecdf calendar|mm1 单个窗口且速率稳定 用泊松到达和指数服务的解析结果，检查长期模拟均值。|mmc 多个同质窗口共用一队 若到达与服务假设成立，用等待概率反推满足时限的台数。|simulation_optimization 还要决定怎样排班 在同一批到达记录下比较服务配置，保留独立重复确认超时率。
mm1 单台排队 ecdf line|mmc 增加服务台 考虑共用队列的并发完成速率，重算等待概率而非平分单台时间。|queue 实际到达率有高峰 改用逐次到达与完工的事件记录，保留时段、服务时长和优先级。|markov 为什么人数可以递推 到达或离开只改变一个人，先理解状态转移，再区分连续时间的速率与概率。
mmc 多台排队 interval line|mm1 如何核对多台公式 令服务台数为一，检查全忙概率和平均等待是否退化成单台结果。|queue 服务台速度不同 按台跟踪下次可用时刻，不再假设所有忙台的完成速率相同。|sensitivity 余量够抵御高峰吗 在稳定区间内改变到达率和服务率，检查服务承诺何时失守。
#统计与不确定性 statistical-analysis
bootstrap 自助重抽样 interval hist|monte_carlo 有可信的输入分布 从指定分布抽取整组输入，区分模型随机性与样本估计误差。|hypothesis 想知道差异是否偶然 按原实验分配机制构造零假设下的对照，区分重抽样与标签置换。|bayesian 数据少且有先验资料 将历史信息明确写入先验，检验后验区间对先验选择的依赖。
bayesian 贝叶斯更新 ridge band|naive_bayes 想判别新样本类别 在给定类别后各特征近似独立时，把各项证据和先验合成类别概率。|bootstrap 希望减少先验影响 对同一估计量重抽样，比较抽样区间和后验区间的含义。|state_space 未知量随时间变化 先用转移规律推进上一期的后验，再用本期测量更新。
monte_carlo 蒙特卡洛模拟 hist fan|bootstrap 联合分布难以指定 观测足够时保留原有成组结构重抽，估计样本变化引起的波动。|sobol 哪一部分噪声最重要 在输入独立时构造配对样本，将输出方差分解到各输入与交互。|simulation_optimization 还要从多种策略中选优 对候选共用随机情景减少差异的噪声，再独立验证入选者。
hypothesis 置换检验 hist paired|bootstrap 除了显著还要看差多少 按原始抽样单位重建估计量的分布，给出效应量区间。|causal 政策没有随机分配 若有对照与前后记录，可在平行趋势证据下估计政策效应。|ranking 分组是两两交手 赛程和对手强弱会影响胜场差异。先估计对阵胜率，再按原赛制构造对照。
causal 双重差分 paired line|did 政策分批实施 逐个批次重选同期对照，避免已经实施的对象继续充当对照。|regression 两次差分如何进模型 用组别、时间和交互项写出四格均值，复核交互系数。|sensitivity 平行趋势可能有偏差 扣除几种合理的额外趋势差，看多大变化会让估计效应翻转。
did 分期双重差分 interval heatmap|causal 只有一批同时启动 从两组两期的反事实比较入手，明确双重差分需要的识别假设。|bootstrap 同一地区反复观测 按独立处理群组重抽并重建批次效应，检查对照组是否仍然充足。|sensitivity 远期只剩早批次 限定共同观察期并调整批次权重，区分暴露时长与样本组成的影响。
survival 生存分析 line band|bootstrap 曲线尾部不可靠 按独立个体连同删失信息重抽，查看指定时刻的存续估计。|logistic 只关心固定时限 若每人都能完整观察到时限，可将此前是否发生转成二分类目标。|hypothesis 比较两组存续模式 按设计选择可交换的组别，使用能保留删失和风险集的统计量。
ranking 两两胜负模型 bump calibration|logistic 还要考虑主场等条件 将对阵双方编码成特征差，再加入主场变量估计获胜几率。|bayesian 新队交手记录太少 给实力设共同先验，用区间表达少量比赛留下的不确定性。|bootstrap 想知道排名多稳定 按合适的独立比赛单位重抽，重新估计排名并检查对阵图是否仍连通。
sensitivity 局部敏感性 tornado line|morris 参数很多且预算有限 在多个起点轮流改一个输入，先筛出通常影响较大的参数。|sobol 参数可能共同起作用 若各输入可独立抽样，比较单独影响与包括交互的总影响。|robust 小扰动就改变最优解 把可接受的变动写成情景，选出在这些情景下仍能满足约束的方案。
morris Morris筛选 scatter tornado|sobol 需要量化交互 对筛出的少量独立变量继续做方差分解，确认较大波动来自哪里。|sensitivity 哪个范围会改变决定 将高影响变量放回原始单位，在基准附近找触及决策门槛的位置。|monte_carlo 需要实际超限概率 筛选轨迹不代表实际分布，需按输入联合规律重新模拟。
sobol Sobol方差分解 paired bar|morris 一次运行很昂贵 用少量轨迹先筛选，降低随后对全部列做配对试验的成本。|monte_carlo 指数误差从哪里来 检查抽样分布、独立性与模拟次数，再看配对估计的波动。|sensitivity 哪些参数实际可控 总影响大不等于可操作，回到允许范围检查调整能否触及决策线。
#综合评价与博弈 math-modeling-solver
ahp 层次分析法 radar bar|topsis 权重有了怎样给方案排位 用归一后的指标和权重计算每个方案离理想点与最差点的距离。|entropy 专家意见分歧很大 对照数据区分度给出的权重，报告排序是否依赖专家偏好。|fuzzy 指标只适合分级 用局部偏好分配指标权重，再按等级隶属度汇总评价，避免强行切出硬边界。
entropy 熵权法 bar heatmap|topsis 怎样把权重变成名次 将权重作用在同向化后的指标上，比较各方案与理想解的距离。|critic 多项得分几乎重复 单列差异没有处理列间关系，再检查相关程度对权重的影响。|ahp 指标重要却几乎没差异 通过成对判断表达价值偏好，并把不可让步的安全要求单独列为约束。
critic CRITIC赋权 correlation bar|entropy 只看本列差异会怎样 去掉列间冲突的影响，比较两套权重造成的名次变化。|topsis 希望输出综合排名 加权后构建两个理想点，复查权重较高的列是否主导了总距离。|gra 已有目标序列 将得到的指标权重交给关联分析，逐项衡量对象与目标的接近程度。
topsis TOPSIS排序 radar bump|entropy 缺少外部权重 用候选之间的差异衡量指标区分度，记录样本变化对权重的影响。|dea 有明确投入与产出 若研究目标是效率，比较各单位能否用更少投入完成相同产出，区分效率与总评分。|vikor 不希望优势掩盖短板 将最大单项缺口和总缺口拆开，检查两种取舍下是否仍推荐同一方案。
vikor VIKOR折中排序 parallel bump|topsis 更关注整体接近程度 与理想点距离排名对照，定位因最大缺口而被调整的方案。|sensitivity 短板该占多大分量 扫描折中系数，观察领先优势与稳定性判据何时改变。|ahp 缺口重要性还没定 用同一层级下的成对判断确定各列权重，再比较加权缺口。
fuzzy 模糊综合评价 stack heatmap|ahp 不同指标发言权不同 从层级偏好获得权重，再对各行等级支持度做加权汇总。|sensitivity 等级边界难定 小幅移动相邻代表点，检查最高支持等级与第二名的差距。|topsis 还要在同一级内排序 保留原始连续指标，通过距理想点的差异比较等级内对象。
dea 包络效率 scatter bar|lp 如何算出效率值 把同行组合与投入收缩写成线性约束，逐个对象最小化收缩比例。|sensitivity 参照对象是否稳定 逐项调整数据或剔除极端前沿单位，查看效率分数和参照集合。|topsis 目标是综合表现而非效率 若投入产出机制缺乏依据，可改按统一指标偏好比较相对接近度。
gra 灰色关联 line heatmap|sensitivity 分辨系数影响排序吗 用相同参考序列扫描分辨系数，比较名次交换与局部差异。|entropy 各位置该如何加权 若位置代表不同指标，可用各列实际区分度建立一份权重基准。|topsis 还想惩罚接近最差值 灰色关联针对给定参照，另与同时考虑正负理想点的方法对照。
game_theory 双矩阵博弈 heatmap art-branch|lp 双方收益恰好零和 将最坏对手下的期望收益写成保证下界，求双方混合策略。|sensitivity 收益值来自估计 扰动关键收益，检查最佳反应和均衡支持集合是否改变。|multiobjective 想比较联合方案 检查均衡是否存在双方都能改善的替代点，再讨论合作条件。
#优化与规划 math-modeling-solver
lp 线性规划 contour bar|milp 不能只启用半个设施 增加二元开关，把固定费用和启用条件一起建模。|nonlinear 收益随用量改变 单位收益无法相加时，保留曲率并检查约束下的局部最优。|robust 资源上限不确定 把可能出现的供给写成多组限制，计算同时可行的保守方案。
milp 混合整数规划 convergence gantt|lp 想知道还能节省多少 放宽整数要求得到乐观界，与当前可行解比较求解差距。|facility 有开站与服务分配两层决定 通过启用开关约束服务关系，检验是否出现未建先用。|route 车辆出现脱离仓库的小圈 增加累计载重或连通性约束，保证每个子行程能从仓库恢复。
nonlinear 非线性优化 contour surface|lagrange 找到的点能停吗 回到原始约束检查可行性、乘子符号和梯度平衡。|pso 多个初始点结果不同 在有界区域用群体搜索补充候选，再用相同原目标核验。|bayes_opt 目标评估过于昂贵 用代理模型估计候选价值，集中真实计算在有希望的区域。
lagrange 拉格朗日与KKT contour surface|nonlinear 方程太大无法手解 数值迭代产生候选后，用最优性残差核验是否符合约束。|sensitivity 资源放宽能省多少 以乘子估计局部变化，再重新求解检验边际估计何时失效。|lp 目标与约束都是线性的 用对偶界核实候选解，并核对约束影子价格的符号与单位。
multiobjective 多目标优化 pareto parallel|nsga2 前沿形状复杂或离散 通过非支配分层与拥挤距离保留一组分散的近似折中解。|topsis 前沿上仍有很多候选 在保留原目标值的同时标明决策偏好，用理想距离辅助选择。|game_theory 不同目标由不同人掌控 当各方分别决定行动时，需要分析单方偏离的收益，检验折中点能否自愿维持。
robust 鲁棒优化 parallel tornado|lp 各情景成本是线性的 用一个共同上限覆盖每种情景，把最坏成本转成线性目标。|monte_carlo 想了解通常表现 若另有可信概率，独立模拟实际损失分布，量出为防极端付出的日常代价。|multiobjective 希望平衡平均与最坏表现 分别保留两项成本，展示提升最坏保障要牺牲多少平均收益。
dynamic_programming 动态规划 art-branch heatmap|markov 未来状态带有随机性 给定状态和动作估计下一步分布，再计算后续代价的期望。|shortest_path 每个状态只有确定的后继 把时期和状态合成节点，用分层图上的路径成本核对递推。|simulation_optimization 状态空间大到无法列表 先定义一组低维策略，用独立样本估计各自长期代价。
simulation_optimization 仿真优化 convergence paired|queue 代价是排队和等待 先用顾客到达与服务时长重建每条策略下的完整过程，再按同一时窗比较。|bayes_opt 完整评估太耗时 用能处理观测噪声的代理模型筛选下一处，保留预算独立核验。|robust 罕见情况也必须满足约束 将不可接受的失败情景单独列为硬性条件，别让平均值掩盖它们。
heuristic 2-opt路径改良 route convergence|simulated_annealing 每次换边都变差 仍在同一合法邻域搜索，按温度允许暂时绕远以跳出局部最优。|aco 起始路线决定最终效果 先通过多条路径积累选边经验，再对产生的合法路线局部改良。|route 一条路线装不下全部货物 增加分车与载重约束，再考虑单车内部或车与车之间的交换。
ga 遗传算法 convergence parallel|nsga2 缺乏目标间换算比例 按非支配层级替换单目标排名，保留多种取舍方案。|pso 参数是连续位置 对照速度更新与交叉变异，按相同目标评价次数比较。|simulated_annealing 种群维护成本较高 把同一编码下的一次合法变动作为邻域，比较单轨迹搜索。
simulated_annealing 模拟退火 convergence line|heuristic 路径扰动怎么设计 将换边与翻转作为候选操作，先核对路径闭合与新旧成本差。|ga 单条轨迹过于依赖起点 同时保留若干差异化方案，通过重组产生新的搜索方向。|sensitivity 降温安排是否影响结论 改变初温与冷却速度，固定评价次数，比较多次重复的最好可行值。
pso 粒子群优化 convergence contour|nonlinear 群体聚集后仍需精修 当目标光滑时，用高质量粒子作为局部求解初值，复查可行性。|ga 决策含排列或开关 改用可保持编码合法的交叉和变异，减少连续位置强制取整的偏差。|bayes_opt 每次粒子评价成本很高 把已有评估给代理模型，按预期改进决定下一次真实求值。
aco 蚁群算法 route convergence|heuristic 路线局部仍有交叉 对构造完成的可行解试做换边，重新核算涉及的弧费用。|route 需要多车并满足容量 用载重和仓库约束定义下一步候选集，独立恢复每台车的完整路线。|dijkstra 只需要非负边上的最短路 若没有全局访问限制，直接用确定性最短路提供精确基准。
nsga2 NSGA-II pareto parallel|multiobjective 怎样定义一组好方案 先统一各目标方向，理解互不支配和偏好筛选的区别。|ga 只剩一个明确目标 若已确定合理换算标准，比较普通遗传搜索在相同预算内的结果。|vikor 决策者还关心单项短板 对非支配集比较最大缺口和总缺口，报告缺乏明显优势时的替代项。
bayes_opt 贝叶斯优化 contour convergence|gpr 哪些位置还不确定 通过核函数和观测噪声求各候选点的条件均值与方差。|simulation_optimization 同一个点多次运行不同 分开处理仿真噪声与真实差异，独立重跑最终推荐位置。|pso 代理函数本身难以优化 在连续有界空间内搜索便宜的采集函数，把真值预算留给入选点。
#空间与网络 networkx
shortest_path 最短路径 route network|dijkstra 边非负且从单点出发 可以直接确定当前距离最小的点，省去反复扫描所有边。|floyd_warshall 任意两点之间都要查询 用统一的中转点顺序更新全表，保留下一跳还原路径。|route 车辆要连续服务多地 将点对最短路作为成本矩阵，再决定服务次序、分车和容量。
dijkstra Dijkstra单源最短路 route network|shortest_path 存在负代价边 当前最短报价未必可靠，改按允许边数更新并检查可达负环。|floyd_warshall 需要许多起点的结果 在稠密小图上一次建立全点对距离，比较与重复单源计算的成本。|facility 怎样根据路程选站 从候选站与需求点计算实际路程，再优化选址和服务分配。
floyd_warshall Floyd全点对最短路 heatmap route|dijkstra 只查询少量起点 非负稀疏网络可逐个起点计算，避免存整张稠密距离表。|network 谁能最快到达全网 汇总点对距离计算接近程度，断开点对要明确计分方式。|route 已知每对客户的路程 将距离表作为车辆路径的移动成本，恢复时再展开各段真实道路。
flow 最小费用流 sankey network|max_flow 先问现有容量够不够 忽略费用，在补齐供需节点后检查最大可送达量与瓶颈。|lp 想证明费用无法再降 将各点流量平衡与边容量列入线性模型，核对最优值。|facility 还没决定从哪些站供货 在运输分配之上增加启用开关，禁止使用尚未设立的站点。
max_flow 最大流与最小割 sankey network|flow 送足之后还要控制成本 固定需求或已求得的最大流量，再用每单位费用分配通道。|network 瓶颈节点失效会怎样 删除候选节点后重算输送能力，对照最短路效率的损失。|lp 容量还受共同资源约束 把共享的预算或线路上限和各节点守恒一起写入线性模型。
network 网络中心性 network heatmap|shortest_path 哪些点对依靠同一通道 先建立距离和路径信息，存在并列路径时按比例分摊中转贡献。|max_flow 中转频繁等于真正瓶颈吗 加入容量限制，通过最小割与失效前后的最大流变化核对。|spatial 连接相近的地区属性也相似吗 把合理的邻接关系写成权重矩阵，检验偏差乘积是否异常。
facility 设施选址 coverage voronoi|dijkstra 直线距离不代表服务时间 在非负道路成本上计算真实可达距离，排除无法服务的配对。|milp 选址和分配必须联动 让服务变量受站点开关与容量共同限制，再核对整数最优界。|route 选好站后还要组织配送 把选中的站点和分配的客户传给车辆路径模型，检查车数与服务次序。
route 车辆路径CVRP route gantt|milp 怎么证明分车符合要求 把访问次数、仓库进出与累计需求写成约束，并报告解的上下界。|heuristic 已有可行路线但有绕路 对每条车次分别交换两条边，在不改变载重的前提下减少路程。|aco 客户太多难以穷举 在构造每一步时排除容量不足的选择，通过多轮反馈寻找候选路线。
spatial 空间自相关 heatmap scatter|network 哪些地方算作邻居 从接壤、路网或真实联系建立邻接关系，再决定是否标准化各行。|hypothesis 聚集会不会只是偶然 在满足可交换性时保持邻接矩阵不变，重排观测值产生参照分布。|sensitivity 换个边界还成立吗 比较不同邻接规则与空间尺度下统计量的方向和显著性。
`;
const nodes=new Map(),families=[];
let family,skill;
for(const row of rows.trim().split('\n')){
 if(row.startsWith('#')){[family,skill]=row.slice(1).split(' ');families.push(family);continue}
 const [head,...tail]=row.split('|'),[id,name,...charts]=head.split(' ');
 const edges=tail.map(x=>{const [to,when,why]=x.trim().split(' ');return {to,when,why}});
 nodes.set(id,{id,name,charts,family,skill,edges});
}
const overrides={
 ode:'sympy',pde:'matlab',system_dynamics:'matlab',markov:'statistical-analysis',agent_based:'networkx',inverse:'uncertainty-and-units',spatial:'geopandas',lagrange:'sympy',nsga2:'pymoo',multiobjective:'pymoo',simulation_optimization:'experimental-design',sensitivity:'uncertainty-and-units',bayesian:'pymc',gpr:'scikit-learn',survival:'scikit-survival',lstm:'aeon',mixed_effects:'statsmodels',ranking:'statsmodels',bayes_opt:'experimental-design',shap:'shap'
};
const arr=()=>Array.from(nodes.values()),node=id=>nodes.get(id),name=id=>node(id).name,model=id=>D.methods.find(m=>m.id===id),measures=[['plain','核心思路'],['inputs','需要的数据'],['outputs','交付结果'],['assumptions','成立条件'],['baseline','先和谁比'],['validation','如何验证'],['pitfalls','容易出错'],['cost','计算代价'],['sensitivity','稳健性检查']];
const outbound=id=>node(id).edges,incoming=id=>arr().flatMap(n=>n.edges.filter(e=>e.to===id).map(e=>({...e,from:n.id})));
const routes=(id,mode='',others=[])=>'knowledge/'+[id,mode,...others].filter(Boolean).join('~');
const modeMap={map:'关系图',compare:'横向对比',resources:'配套资料'};
const attrs=(a,v)=>`data-kn="${a}" data-arg="${esc(v)}"`;
const button=(a,v,t,c='btn mini')=>`<button type="button" class="${c}" ${attrs(a,v)}>${esc(t)}</button>`;
const destinations=(id,mode)=>routes(id,mode,mode==='compare'?outbound(id).slice(0,2).map(e=>e.to):[]);
const tx=(id,k)=>model(id)[k]||'暂缺';
const familyMenu=(selected='')=>opt('','全部方向',!selected)+families.map(f=>opt(f,f,f===selected)).join('');
function parse(arg=''){
 let [id,mode,...others]=arg.split('~');
 if(!node(id))id='regression';
 if(!Object.hasOwn(modeMap,mode))mode='map';
 const compare=[...new Set([id,...others.filter(o=>node(o))])].slice(0,4);
 if(mode==='compare'&&compare.length===1&&!others.length)compare.push(...outbound(id).slice(0,2).map(e=>e.to));
 return {id,mode,compare};
}
function nav({id,mode,compare}){
 const n=node(id);
 return `<div class="knHead"><h1>算法知识网络</h1><div class="knTools">
 <div class="knFinder"><input aria-label="搜索算法或问题" type="search" placeholder="搜索 ${nodes.size} 种算法或输入遇到的问题" id="knFind" autocomplete="off">
 <div class="knResults" hidden><select id="knGroup" aria-label="选择方向">${familyMenu()}</select><div id="knHits"></div></div></div>
 ${go('kit','任务组装器 →','btn')}</div></div>
 <div class="knNav"><div>${Object.entries(modeMap).map(([k,t])=>go(k==='compare'&&mode==='compare'?routes(id,k,compare.length===1?['only']:compare.slice(1)):destinations(id,k),t,k===mode?'isHere':'')).join('')}</div>
 <div class="knQuick">${go('methods/'+id,'原理讲义 ↗')+go('acceptance/'+id,'验收成果 ↗')}</div></div>
 <div class="knContext"><select id="knChoice" aria-label="切换当前算法">${families.map(f=>`<optgroup label="${f}">${arr().filter(x=>x.family===f).map(x=>opt(x.id,x.name,x.id===id)).join('')}</optgroup>`).join('')}</select>
 <span>${esc(n.family)}</span><small>${esc(model(id).theory.title)}</small></div>`;
}
function graph(id){
 const n=node(id),m=model(id),back=incoming(id);
 const paths=n.edges.map((e,i)=>`<article class="knNode knN${i}">
 <a href="#${routes(e.to)}"><strong>${e.when}</strong><span>${name(e.to)} →</span><p>${e.why}</p></a>
 ${go(routes(id,'compare',[e.to]),'比较两者','knPair')}</article>`).join('');
 return `<div class="knMap">
 <div class="knRoot"><span>当前方法</span><h2>${esc(n.name)}</h2><p>${esc(m.plain)}</p><div class="buttons">${go('methods/'+id,'读讲义')+taskKit.addButton('method:'+id)}</div></div>
 <svg class="knLines" viewBox="0 0 100 300" preserveAspectRatio="none" aria-hidden="true">
 <path d="M0 150H15C63 150 31 50 82 50H98M0 150H98M0 150H15C63 150 31 250 82 250H98"/>
 </svg><div class="knFork">${paths}</div></div>
 <div class="knTrail"><span>还有哪些方法会用到它？</span>${back.length?back.map(e=>`<a href="#${routes(e.from)}" title="${e.when} · ${e.why}">${name(e.from)}</a>`).join(''):'当前没有指向这里的分支'}</div>
 <div class="knFoot"><div><strong>选择下一步</strong><p>沿分支切换方法，或把当前方法与某一分支放在同一张表中比较。</p></div>
 <div class="buttons">${button('sendMap',id,'加入选型说明','btn')+go(routes(id,'resources'),'看论文与配套资料 →','primary')}</div></div>
 <details class="knDetails"><summary>浏览全部方向 · ${nodes.size} 种方法</summary>${families.map(f=>`<div class="knTrail"><span>${f}</span>${arr().filter(x=>x.family===f).map(x=>go(routes(x.id),x.name)).join('')}</div>`).join('')}</details>`;
}
const relation=(id,other)=>{
 const e=outbound(id).find(e=>e.to===other);
 return e?e.when+'。'+e.why:'';
};
function compareText(ids){
 const memo=ids.map(k=>`## ${name(k)}\n${measures.map(([key,t])=>'**'+t+'**　'+tx(k,key)).join('\n\n')}\n\n${ids.map(o=>relation(k,o)?'→ '+name(o)+'　'+relation(k,o):'').filter(Boolean).join('\n')}`).join('\n\n');
 return '# 方法比较\n\n先说明任务的输入、输出、限制和验证目标。若候选回答不同问题，明确各自用途，不要强行排名。对可比较的方法，固定评估对象与预算，报告基准差异、误差和不适用情形。\n\n'+memo;
}
function compareView(ids){
 const suggestions=[...new Set(ids.flatMap(k=>outbound(k).map(e=>e.to)))].filter(k=>!ids.includes(k));
 const entry=ids.map((k,i)=>`<th scope="col"><div>${go(routes(k),name(k))}${ids.length>1?`<button type="button" ${attrs('drop',k)} aria-label="移除${name(k)}">×</button>`:''}</div></th>`).join('');
 const reasons=ids.flatMap(k=>ids.map(o=>[k,o,relation(k,o)])).filter(([, ,t])=>t);
 return `<div class="knPick"><div class="buttons">
 <select id="knPick" aria-label="添加比较算法" ${ids.length===4?'disabled':''}>${opt('',ids.length===4?'已选 4 种，移除后再添加':'＋ 添加比较算法')+families.map(f=>`<optgroup label="${f}">${arr().filter(n=>!ids.includes(n.id)&&n.family===f).map(n=>opt(n.id,n.name)).join('')}</optgroup>`).join('')}</select>
 ${button('clear','','只留当前方法','ghost mini')}</div>
 <div class="buttons">${button('copyCompare','','复制比较表')+button('sendCompare','','比较表与讲义加入任务包','primary mini')}</div></div>
 ${ids.length<4?`<div class="knTrail"><span>关联候选</span>${suggestions.slice(0,5).map(k=>button('plus',k,'＋ '+name(k),'')).join('')}</div>`:''}
 ${reasons.length?`<details class="knDetails" ${reasons.length<=2?'open':''}><summary>什么条件下换用另一种方法？ <small>${reasons.length} 条关联</small></summary><div class="knReasons">${reasons.map(([k,o,t])=>`<div><b>${name(k)} → ${name(o)}</b><p>${t}</p></div>`).join('')}</div></details>`:
 `<p class="knHint">${ids.length===1?'添加另一种方法，最多并列四种。':'这些方法没有直接关联。先核实是否使用相同输入、预测对象与评价指标，再比较数值。'}</p>`}
 <div class="knMatrix" tabindex="0" role="region" aria-label="算法横向比较"><table style="min-width:${96+ids.length*200}px"><thead><tr><th>比较维度</th>${entry}</tr></thead><tbody>
 ${measures.map(([key,t])=>`<tr><th scope="row">${t}</th>${ids.map(k=>`<td>${esc(tx(k,key))}</td>`).join('')}</tr>`).join('')}
 <tr><th>延伸阅读</th>${ids.map(k=>`<td>${go('methods/'+k,'原理讲义')}　${go(routes(k,'resources'),'配套资料')}</td>`).join('')}</tr></tbody></table></div>`;
}
function toolsFor(id){
 const n=node(id),catalog=taskKit.items(),lookup=k=>catalog.find(x=>x.id===k);
 const charts=n.charts.map(key=>catalog.find(x=>x.c?.id===key)).filter(Boolean);
 const skills=[...new Set([overrides[id]||n.skill,n.skill,'verification-before-completion'])].map(k=>lookup('git:'+k)).filter(Boolean);
 const related=D.resources.filter(x=>x.url&&model(id).sources.includes(x.url));
 return {charts,skills,related};
}
function formulas(id){
 const blocks=model(id).theory.steps.map(s=>[s.title,s.blocks.filter(x=>x.math).map(x=>x.math)]);
 return blocks.map(([title,math],i)=>`<details class="knDetails" ${i?'':'open'}><summary>${esc(title)} <small>${math.length} 式</small></summary>
 ${math.map((tex,j)=>`<div class="knEq"><div>${katex.renderToString(tex,{displayMode:true,throwOnError:false,trust:false})}</div>${button('copyMath',i+'.'+j,'复制 LaTeX')}</div>`).join('')}</details>`).join('');
}
function resources(id){
 const n=node(id),m=model(id),{charts,skills,related}=toolsFor(id),cases=D.cases.filter(c=>c.methods.includes(id));
 const section=(title,more='')=>`<div class="knSection"><h2>${title}</h2>${more}</div>`;
 return `<div class="knResources">
 <div class="knFoot"><div><strong>${name(id)} · 建模资料</strong><p>${m.template?'讲义、Python 模板、下方推荐 Skill 与验收要点':'讲义、参考链接、下方推荐 Skill 与验收要点'}。论文和样图可另选。</p></div>
 ${button('sendTools',id,'整组加入任务包','primary')}</div>
 ${section('获奖论文中的线索',go('anatomy','论文结构库 →'))}
 <div class="knPapers" aria-live="polite">正在查找与方法相关的原文位置…</div>
 ${cases.length?`<details class="knDetails"><summary>真题导读里的备选方法 · ${cases.length} 题</summary><div class="knTrail">${cases.map(c=>go('read/'+c.id,c.id+' '+c.name)).join('')}</div></details>`:''}
 ${section('图型与绘制手法',go('figures','全部图型 →'))}
 <div class="knFigs">${charts.map(x=>`<article><a href="#${x.href}"><img loading="lazy" src="${x.img}" alt="${esc(x.title)}"><strong>${esc(x.title)}</strong></a><p>所需数据　${esc(x.c.fields)}</p>${taskKit.addButton(x.id)}</article>`).join('')}</div>
 ${section('实现与复核',go('acceptance/'+id,'前往成果验收 →'))}
 <div class="knList">
 ${m.template?`<div><div><b>Python　${esc(m.function)}()</b><p>${esc(m.template)}${id==='tree'?' · 模板演示随机森林，单树分裂见原理讲义':''}</p></div>${link('methods/'+m.template,'查看模板','btn mini')+taskKit.addButton('method:'+id)}</div>`:''}
 ${skills.map(x=>`<div><div>${go('skills/'+x.id,x.title)}<p>${esc(x.hint)}</p></div>${taskKit.addButton(x.id)}</div>`).join('')}
 ${m.sources.map(src=>`<div><div>${link(src,related.find(r=>r.url===src)?.title||new URL(src).hostname)}<p>${esc(src)}</p></div>${related.find(r=>r.url===src)?taskKit.addButton('url:'+related.find(r=>r.url===src).id):''}</div>`).join('')}
 </div>
 ${section('原理公式','<div class="buttons">'+button('allMath',id,'复制全部 LaTeX')+go('methods/'+id,'读完整推导 →')+'</div>')}
 ${formulas(id)}
 ${section('论文表达',go('expressions/'+id,'中英表达库 →'))}
 <div class="knText"><p>${esc(m.theory.cn)}</p><p lang="en">${esc(m.theory.en)}</p>
 <div class="buttons">${button('copyPair',id,'复制中英段落')+button('addPair',id,'段落加入任务包')}</div></div>
 ${section('验收前先向队友确认',go('acceptance/'+id,'验收成果 →'))}
 <ol>${m.theory.ask.map(q=>`<li>${esc(q)}</li>`).join('')}</ol></div>`;
}

function page(arg){
 const s=parse(arg),{id,mode,compare}=s;
 return `<section id="kn">${nav(s)}${mode==='compare'?compareView(compare):mode==='resources'?resources(id):graph(id)}</section>`;
}
function paperList(id,records,limit=5){
 const root=$('#kn .knPapers');if(!root)return;
 const papers=new Map(D.papers.map(p=>[p.id,p]));
 const hits=records.filter(r=>papers.has(r.id)&&r.pages.length);
 root.innerHTML=hits.length?`<p class="knHint">正文检索命中 ${hits.length} 篇。点页码查看上下文，再核对作者是否实际采用了该方法。</p><div class="knList">
 ${hits.slice(0,limit).map(r=>{
  const p=papers.get(r.id);
  return `<div><div>${go('anatomy/'+r.id+'~'+id,r.id+' · '+(p.title||p.topic_zh))}<p>${esc(p.award)}　${go('anatomy/'+r.id+'~'+id,'PDF 第 '+r.pages.slice(0,6).join('、')+' 页'+(r.pages.length>6?' 等':''))}</p></div>${window.paperPeek?.button(r.id,r.pages[0])||''}${button('cite',r.id,'论文与页码加入任务包')}</div>`;
 }).join('')}</div>${limit<hits.length?button('more',limit+10,'继续查看 '+Math.min(hits.length-limit,10)+' 篇'):''}`
 :`<p class="knHint">可检索的论文正文中没有找到该方法的明确关键词。可尝试其他名称，或按研究问题在${go('anatomy','结构库')}检索。</p>
 <div class="knTrail"><span>改查相邻方法</span>${outbound(id).map(e=>go(routes(e.to,'resources'),name(e.to))).join('')}</div>`;
}
function bind(arg){
 const root=$('#kn'),s=parse(arg),{id,mode,compare}=s,n=node(id),m=model(id),pair=m.theory.cn+'\n\n'+m.theory.en;
 const find=$('#knFind'),group=$('#knGroup'),hits=$('#knHits'),menu=$('#kn .knResults');
 const navTo=(k,others)=>{location.hash=others?routes(k,'compare',others):destinations(k,mode)};
 const update=ids=>navTo(ids[0],ids.length===1?['only']:ids.slice(1));
 const refresh=()=>{
  const q=find.value.trim().toLowerCase().split(/\s+/);
  const matches=arr().filter(x=>!group.value||x.family===group.value).map(x=>{
   const item=model(x.id),label=[x.id,x.name,item.title].join(' ').toLowerCase(),full=[label,x.family,item.tags,item.keywords,item.plain,item.inputs,item.outputs,item.pitfalls,item.theory.title,...x.edges.flatMap(e=>[e.when,e.why])].join(' ').toLowerCase();
   return {x,score:q.every(t=>full.includes(t))?q.filter(t=>label.includes(t)).length:-1};
  }).filter(e=>e.score>=0).sort((a,b)=>b.score-a.score);
  hits.innerHTML=matches.map(({x})=>go(destinations(x.id,mode),x.name+' · '+x.family)).join('')||blank('没有匹配的方法。试试“共线”“排名”或“服务台”。');
 };
 find.onfocus=find.oninput=find.onclick=()=>{menu.hidden=false;refresh()};
 group.oninput=refresh;
 root.querySelector('.knFinder').onfocusout=evt=>{if(!evt.currentTarget.contains(evt.relatedTarget))menu.hidden=true};
 root.querySelector('.knFinder').onkeydown=e=>{
  if(e.key==='Escape'){find.focus();menu.hidden=true}
  if(e.target===find&&hits.firstElementChild?.href&&menu.hidden===false){
   if(e.key==='Enter'&&!e.isComposing){e.preventDefault();hits.firstElementChild.click()}
   if(e.key==='ArrowDown'){e.preventDefault();hits.firstElementChild.focus()}
  }
 };
 $('#knChoice').onchange=e=>navTo(e.target.value);
 if($('#knPick'))$('#knPick').onchange=e=>{if(e.target.value)update([...compare,e.target.value])};
 let papers=[];
 if(mode==='resources'){
  Promise.resolve().then(()=>anatomy.byMethod(id)).then(records=>{if(root.isConnected)paperList(id,papers=records)})
   .catch(()=>{if(root.isConnected)root.querySelector('.knPapers').innerHTML='论文索引暂不可用，请稍后重试。'+go('anatomy','打开结构库 →')});
 }
 root.onclick=e=>{
  const el=e.target.closest('[data-kn]');if(!el)return;
  const {kn,arg:v}=el.dataset;
  const attach=(title,text,ids=[],category='算法选型')=>taskKit.attach({title,text,ids,category,href:location.hash.slice(1)});
  if(kn==='sendMap')attach(n.name+' · 方法选择','# '+n.name+'\n\n'+m.theory.title+'\n\n'+n.edges.map(x=>'## '+x.when+' → '+name(x.to)+'\n'+x.why).join('\n\n')+'\n\n请结合实际数据、目标和假设逐条核实。仅采用满足条件的分支。',['method:'+id]);
  if(kn==='drop')update(compare.filter(k=>k!==v));
  if(kn==='clear')update([id]);
  if(kn==='plus')update([...compare,v]);
  if(kn==='copyCompare')copy(['比较维度\t'+compare.map(name).join('\t'),...measures.map(([k,t])=>t+'\t'+compare.map(x=>tx(x,k)).join('\t'))].join('\n'));
  if(kn==='sendCompare')attach(compare.map(name).join(' / ')+' · 比较',compareText(compare),compare.map(k=>'method:'+k));
  if(kn==='more')paperList(id,papers,+v);
  if(kn==='cite'){
   const pages=papers.find(p=>p.id===v)?.pages;
   if(pages)attach(v+' · '+n.name,'在 '+v+' 的 PDF 第 '+pages.join('、')+' 页检出与「'+n.name+'」相关的词语。先核对这些段落属于实际建模、对照还是引用，再说明其适用条件。若无原件请索取，不能把关键词命中当作方法使用证据。',['paper:'+v],'论文线索');
  }
  if(kn==='copyMath'){
   const [i,j]=v.split('.').map(Number);
   copy(m.theory.steps[i].blocks.filter(x=>x.math)[j].math);
  }
  if(kn==='copyPair')copy(pair);
  if(kn==='allMath')copy(m.theory.steps.map(s=>'% '+s.title+'\n'+s.blocks.filter(t=>t.math).map(t=>'\\[\n'+t.math+'\n\\]').join('\n')).join('\n\n'));
  if(kn==='addPair')attach(n.name+' · 中英方法段',pair,[],'双语段落');
  if(kn==='sendTools'){
   const {skills}=toolsFor(id);
   attach(n.name+' · 建模与复核',['# '+n.name,'逐项确认数据、假设与用途。不能满足时请先说明缺项，不得虚构结果。',...measures.map(([k,t])=>'**'+t+'**　'+tx(id,k)),'## 交付时回答',...m.theory.ask.map(q=>'- '+q),'## 参考实现与资料',...m.sources.map(src=>'- '+src)].join('\n\n'),['method:'+id,...skills.map(x=>x.id)]);
  }
 };
}
return {page,bind};
})();
