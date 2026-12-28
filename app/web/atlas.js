'use strict';
const atlas=(()=>{
const split=s=>s.trim().split('\n').map(row=>row.split('|'));
const repos=split(`
技能|Alto-R/nature-figure-craft|从论文论点反推图形，检查成稿规格|MIT
技能|HututuWorks/academic-figure|从已有图和数据诊断可读性，规划重绘|Apache-2.0
技能|qhy991/Scientific-Figure-Design|设计可继续编辑的科学示意图|MIT
技能|tulia07/cumcm-chart-polish|数模论文缺图检查与图表润色
技能|panxiande/journal-figure-studio|从草图组织论文配图
技能|kissshhot/research-figure|梳理实验设计、方法流程与结构关系
技能|K-Dense-AI/scientific-agent-skills|查找分析与可视化配套的科研技能|MIT
风格|garrettj403/SciencePlots|查看 Matplotlib 期刊样式表|MIT
风格|faridrashidi/cnsplots|参考生命科学论文的统计图排版|BSD-3-Clause
风格|Phlya/adjustText|避让散点图、地图中的文字标签|MIT
风格|matplotlib/cheatsheets|查阅图元、坐标轴和版式速查表|BSD-2-Clause
风格|rougier/scientific-visualization-book|查阅科学可视化构图和实现范例
统计|matplotlib/matplotlib|绘制误差带、多面板和自定义坐标轴
统计|mwaskom/seaborn|分组分布与统计关系图|BSD-3-Clause
统计|RainCloudPlots/RainCloudPlots|将密度、观测点和区间组合在一起|MIT
统计|scikit-learn/scikit-learn|分类曲线、验证与聚类评估|BSD-3-Clause
统计|statsmodels/statsmodels|检查时间依赖、回归残差|BSD-3-Clause
统计|scipy/scipy|计算层次聚类、密度与空间几何|BSD-3-Clause
统计|has2k1/plotnine|用图层语法组织映射与分面|MIT
空间|geopandas/geopandas|核对坐标系、边界和空间关联|BSD-3-Clause
空间|pysal/spopt|选址与区域划分模型|BSD-3-Clause
空间|holoviz/datashader|将大规模散点按像素聚合|BSD-3-Clause
空间|pydata/xarray|读取多维时空栅格并按坐标切片|Apache-2.0
空间|python-visualization/folium|核对地理点位和交互图层
结构|networkx/networkx|网络结构、节点关系与布局|BSD-3-Clause
结构|mermaid-js/mermaid|用文本维护流程与排期图|MIT
结构|xflr6/graphviz|控制有向图分层和节点依赖|MIT
结构|janosh/diagrams|查阅科学概念与机器学习示意图|MIT
结构|d3/d3-sankey|根据流量安排节点位置与带宽|BSD-3-Clause
决策|tommyod/paretoset|按目标方向筛选非支配方案|MIT
交互|plotly/plotly.py|检查三维视角和多维数据|MIT
交互|vega/vega-lite|用声明式图表规范比较不同编码|BSD-3-Clause
`);
const themes=[
 ['lagoon','青碧白底','白底，深蓝标注，青绿主体，橙色只强调对照。','#FFFFFF #153653 #098B89 #F17A4D #5764AE #96CACC'],
 ['clay','陶土暖纸','暖白底，深褐文字，陶红与蓝绿分组，保留纸张留白。','#FFF9EE #422D3C #BA4834 #268173 #97603F #DBAA63'],
 ['polar','极夜演示','深蓝底，白字与薄荷色线，杏色强调。适合投影，印刷另交白底版。','#12223B #F1F6FA #61DFCA #FFB272 #AC9AFF #517DB2']
].map(([id,name,prompt,c])=>({id,name,prompt,palette:c.split(' ')}));
// 图型、题型、选择依据、数据要求、制作方法、复核重点、相关仓库
const extra=split(`
convergence|算法收敛曲线|优化决策|遗传算法、粒子群与退火，谁先达到同一成本？|进度、追踪指标，分组和重复运行编号可选|横轴按实际记录选择迭代步、计算时间或评估次数，纵轴显示用户关心的指标。只在研究历史最优时计算累计最优值。多组比较统一进度口径，独立重复充分时可附分位带。|保留原始指标的真实波动。仅历史最优序列需核对单调性。早停后不补值，单次运行不画跨运行分位带。|12
gantt|甘特图|优化决策|机器排产、车辆调度、工序并行和交付期限|任务、资源、起止、依赖与截止时间|以开始时刻为左端、持续时间为宽度，按资源分行，依赖相连，虚线标期限。|复算每段工时，核对互斥资源重叠、前置任务和跨日单位。|25
parallel|平行坐标图|综合评价|TOPSIS、熵权评价，多方案的短板在哪些指标？|方案 × 指标矩阵、正负方向、归一化边界|指标各占一轴，统一优劣方向后按固定边界归一，一条折线贯穿一个方案，突出候选并淡化背景。|列出常数列及处理方式，折线交叉随轴序改变，不代表相关系数。|30
radar|雷达图|综合评价|少数方案在相同能力维度上的优势互补|方案、指标、方向、评分上下限|按同一方向与尺度处理得分。固定角序、半径从零开始，最多三组，用轮廓与透明填充区分。|逐轴还原评分。勿按多边形面积排名，指标多时改平行坐标。|12
waterfall|瀑布图|综合评价|预算变化、减排贡献，哪些增减项解释了净变化？|起点、顺序、带符号增量、终点|起止柱从零画起，每一增量接续上一个累计值，用虚线连台阶并标出正负号。|逐项求和核对终点，单列未解释差额，不叠加重叠贡献。|30
bump|名次变化图|综合评价|球队排名、城市竞争力、权重扰动后名次互换|对象、轮次、分值与并列规则|每轮按约定独立排名，第一名置顶。相同对象保持同色，末端直标名称，缺轮断线。|检查并列和参赛范围变化，名次差不能代替分数差。|9
stack|堆积面积图|时间预测|能源结构、分区需求随时间的总量与组成|时期、互斥类别、可加数量|固定堆叠次序和颜色，各层厚度表示当期量。份额图先按期归一并标出分母。|逐期核对顶边与总量，缺测不得填零，负量另画。|31
violin|小提琴与观测点|统计分布|多组等待时间、仿真误差是否偏斜或多峰？|分组、个体观测、样本量、变量边界|同带宽估计各组密度，镜像绘制，叠加轻微抖动的真实点和中位数菱形。|核对尾部越界与小样本平滑假峰。说明宽度归一规则。|14
ridge|山脊密度图|统计分布|多地点出行高峰、季节分布是否整体迁移？|有序组、重复测量值、组内样本数|共享横轴与带宽，按自然顺序错开基线，峰顶留白。时刻跨午夜使用周期密度。|检查每组积分与边界，归一后的峰高不代表人数。|13
calendar|周内时段热图|时间预测|用电、拥堵、客流的工作日和周末高峰|时间戳、时区、负荷或流量、有效天数|按本地星期与小时分箱，先按日汇总再按同类日平均，统一色标，空格加斜纹。|检查节假日、缺时和重复时刻，抽查两个峰值单元的原始记录。|22
correlation|相关系数矩阵|统计分布|多指标筛选、冗余变量与单调关系|样本 × 变量表、缺失策略、相关方法|选定 Spearman 秩相关或 Pearson 线性相关并解释，画下三角，色域固定 −1 至 1，以零为中心，标数值。|核对成对有效样本数，常数列留空，相关不等于因果。|13
tree|层次聚类树|统计分布|地区分型、供应商相似性，如何决定截断高度？|样本标签、标准化特征、距离与连接方法|先统一量纲，再计算层次合并。纵轴给合并距离，按设定阈值着色，保留叶标签。|Ward 要求欧氏几何，核实截断后各簇成员；叶片横向间距没有距离含义。|17
clusters|聚类投影图|统计分布|K-means 客群划分、PCA 降维后各簇重叠多少？|样本、特征、簇标签、投影方法|用同一套变换投影样本和可定义的中心，点形与颜色双编码。PCA 标两轴解释率。|聚类质量回原特征空间验证，非线性投影勿直接平均作中心。|15
bubble|气泡散点图|统计分布|服务压力、规模与效益三个量如何共同变化？|对象、横纵指标、非负规模|点中心编码前两个量，面积按第三量成比例缩放，大点先画。给三个代表面积的图例。|核对面积比和零值显示规则，负值单独编码，勿把半径设成规模。|9
contour|等高线与最优区|优化决策|两个连续参数怎样共同影响损失或收益？|两个参数坐标、目标响应、可行性掩码|按真实网格画填色等值线，标清色标和单位。遮罩不可行区域，星号指出已验证的最佳采样点。|离散参数改格点图。标明插值范围，不把网格最优称为全局最优。|17
surface|三维响应面|优化决策|响应面法、物理模拟、双因素的交互曲率|连续自变量、响应值、试验点、拟合域|绘制稀疏网格曲面并叠加实际试验点，调视角使坡面可读，附俯视等高线。|检查遮挡和外推，离散组合不得光滑连接，标出响应单位。|30
stream|流场与障碍物|空间网络|风场、水流、扩散方向与障碍物绕流|网格坐标、同刻速度分量、边界掩码|按物理比例绘制流线，箭头标方向，颜色表示速度模长，实体内部屏蔽。|检查分量方向与单位，流线密度不能解读为流量，非稳态流线不代表粒子轨迹。|22
voronoi|Voronoi 服务分区|空间网络|平面最近站点、应急选址与设施的理想服务边界|设施坐标、投影、研究区边界|构造最近点 Voronoi 单元，裁切到真实边界，邻区异色并标设施。|处理重合点与无界单元，抽样复核最近距离；道路耗时问题改用路网分配。|19
coverage|设施覆盖图|空间网络|选址、救援、通信基站，哪些需求仍未覆盖？|设施、需求坐标与权重、服务半径或路网时限|区分设施、已覆盖与未覆盖需求。欧氏距离画半透明圈，路网时间画等时区，给出覆盖率。|对服务区取并集去重，手算边界点并核对加权分母，禁用经纬度直接量公里。|20
network|社群网络图|空间网络|社交传播、枢纽识别、合作网络的跨群联系|节点、边、权重、方向、社群标签|固定布局种子，颜色区分社群，跨群边虚线，注明节点大小的指标，孤立点单列。|清点节点和边，避免重复无向边。布局远近不等于真实距离。|24
neural|神经网络结构图|机制流程|多层感知机、预测网络的数据维度如何变化？|输入特征、各层宽度、激活函数、输出维度|从左到右按层排布，标层名和形状，多节点用省略符和实际数量。只画真实连接。|逐层验算维度和参数量，不把卷积或注意力误画成全连接。|27
roc|ROC 曲线|模型验证|不同分类阈值下漏报和误报如何权衡？|独立测试标签、正类、连续得分|遍历阈值，以假阳性率为横轴、真阳性率为纵轴，标随机对角线和 AUC，标业务阈值。|检查正类方向及两类样本数，单一类别无法计算；稀有事件补 PR。|15
pr|精确率召回率曲线|模型验证|故障、欺诈等稀有事件，召回增加会产生多少误报？|正类定义、验证集得分与真实标签|逐阈值统计 TP、FP、FN，横轴召回率，纵轴精确率，以正类比例作水平基线。|标明 AP 或梯形积分的算法，二者不可混称；阈值不得在测试集调优。|15
confusion|混淆矩阵|模型验证|多分类诊断，哪些类别经常互相错判？|真实类别、预测类别、完整类序|行真实列预测，固定类序，格内写频数，若按行归一则另给样本数。|总数等于测试样本量，检查空类别和行列方向，对角和复算准确率。|15
rolling|滚动验证时间窗|模型验证|时间序列如何切分训练和测试以避免未来信息泄漏？|折号、训练区间、间隔、测试区间、预测跨度|每折一行，统一时间轴，以双色块分别编码训练和测试，保留禁用间隔，写明扩窗或滑窗。|检查每折特征可用时间与标签延迟，标准化只在该折训练集拟合。|15
learning|学习曲线|模型验证|增加训练样本能否降低泛化误差？|训练规模、折号、训练与验证指标|按样本规模分别汇总训练及验证分数，配同口径波动带，注明折数与误差方向。|每个规模重训，检查组别或时间泄漏，不能用测试集反复选型。|15
shap|SHAP 蜂群图|模型验证|解释机器学习模型中哪些特征推高或压低预测|逐样本 SHAP 矩阵、对应特征值、输出尺度、基准|按平均绝对贡献排序，横轴放有符号贡献，逐行蜂群避让，色标给特征高低，零线居中。|核对基准加贡献之和与模型输出的尺度和类别，不能以重要性分数伪造点云或因果。|0
acf|自相关图|时间预测|残差仍有周期吗？日、周等滞后是否明显？|等间隔序列、变换、最大滞后|按滞后计算样本自相关，从零竖线到系数点。标明置信带估计假设与水平。|核对缺期与季节周期，非平稳时说明差分，避免把单根越界当作确证。|16
fan|扇形预测区间|时间预测|蒙特卡洛模拟、库存与人口预测的不确定性如何扩大？|时点、路径标识、模拟值或预测分位数|逐时刻取中位数与多层对称分位区间，由外到内递深着色，注明覆盖水平和预测起点。|核查分位数嵌套，点态覆盖不同于整条路径覆盖，真实观测单独编码。|16
ternary|三元配比图|综合评价|配方优化、能源组合，三个占比如何约束可行解？|三种非负成分、固定总量、性能指标|以三顶点代表纯组分，按重心坐标落点，三边刻度与平行网格一致，颜色编码性能。|复核三分量之和与三个纯点位置，零总量排除并报告，不能丢失第四成分。|30
rose|方向玫瑰图|空间网络|风向、迁徙、车辆朝向是否偏向某些方位？|方向角、权重、静风规则、角度约定|按等角宽统计频率，北为零顺时针，半径表示百分比，标静风占比与来向或去向。|合并跨零度扇区，核对分母与频率和，说明半径编码，勿按面积读值。|12
markov|马尔可夫状态转移图|机制流程|天气、健康、设备状态下一期如何变化？|状态、转移计数或矩阵、时间步长|行表示起点，按行归一，节点表示状态，双向弧错开，边标概率，保留自环。|每行概率含自环应合计为一，零样本行标未知，注明被隐藏的小概率质量。|24
`);
const classic=split(`
line|时间预测|多地人口、销量或政策情景的趋势何时分化？|抽查断点两端与起止年份，避免连接没有时间顺序的类别。|12
band|时间预测|单条预测带、均值估计的精度随时间如何变化？|核查逐点上下界次序，区分均值置信区间与个体预测区间。|16
scatter|统计分布|投入与产出、温度与负荷之间有无非线性关系？|抽查高杠杆点，检查组内趋势与混合趋势是否相反。|13
bar|综合评价|城市评分、资源总量或类别频数的静态排序|复算并列与尾部类别，确认长标签完全显示。|18
interval|模型验证|比较多组回归效应、重复实验的估计精度|逐组核实置信水平、区间算法与参考线。|16
paired|综合评价|同一地区干预前后、同一样本两模型的变化幅度|逐项核对配对键，报告只出现一次的对象。|12
box|统计分布|各算法重复实验的波动、离群值和中位数|列出每组样本量，核对四分位定义和重复点。|14
ecdf|统计分布|等待时间达标率、损失超过阈值的概率|核实阈值处等号方向与并列观测跳幅，末值应为一。|13
hist|统计分布|单变量偏态、多峰和长尾的初步探索|核对箱边界、总频数和单位，改一档箱宽复查。|13
heatmap|统计分布|参数组合、区域时段或模型误差矩阵的热点|抽查行列是否转置，区分空值与数值零。|13
hexbin|统计分布|海量轨迹点或交易散点遮挡严重，观测集中在哪里？|核对格内计数和总观测数，说明对数色标与空格。|21
parity|模型验证|回归预测在高值区是否系统低估？|画 y=x 参考线，抽查最大偏差，切勿用拟合线代替一致线。|15
residual|模型验证|检查拟合误差、异方差和遗漏的非线性|逐行重算残差符号，分组检查异常点和方差。|16
calibration|模型验证|风险模型给出的发生概率是否可靠？|核对概率恰为 1 的样本归入最后一箱，画理想对角线。|15
pareto|优化决策|多目标规划中成本与排放的取舍|抽取前沿点逐一复查支配关系，离散方案间不要暗示可连续插值。|29
tornado|优化决策|敏感性分析中哪个假设最能改变结论？|低与高按输入方向标记，检查负向响应与基准零线。|12
route|空间网络|物流配送、巡检、旅行商 TSP 的访问顺序|逐车核对首尾、重复停靠和遗漏，方向用箭头标注。|20
flow|机制流程|算法依赖、并行建模和验证分支的技术路线|按边表逐条核对方向，所有结果都能追溯到输入。|26
sankey|机制流程|能源去向、人口迁移、类别转换的数量分配|核对每个节点收支和损耗，检查带宽比例与交叉。|28
`);
const art=split(`
flow|论文总览、数据清洗到求解的研究路线|阶段、输入、输出、依赖|沿阅读方向排阶段，主链编号，每步只留动词短语和产物，验证失败用标注回边。|检查上一步产物能否直接传给下一步，并行任务不能误画成串行。|25
mechanism|生态、经济与物理过程的驱动路径|变量、方向、正负关系、证据等级|按驱动因素、中介与结果分列，边标正负，假设用虚线。|核对每条边的机制依据，相关关系不要加因果箭头。|5
branch|分类规则、政策触发、决策树和异常处理|条件、阈值、分支结果、默认路径|判断用菱形，出边写互斥条件，终点标动作，共享节点合并。|代入阈值与空值，确保路径完备且无重复。|26
feedback|系统动力学、供需调节和种群反馈|变量、作用方向、时滞与回路|分开布局增强环和调节环，标每条边的极性与延迟，注明回路编号。|沿环相乘核实极性，区分存量和变化率。|25
abstract|摘要页用一张图概括问题、方法和发现|研究对象、核心方法、可验证结果与限制|左侧画情境，中部用最少节点画核心模型，右侧只放有数据支撑的发现，用统一矢量图标串联。|每个结果回查正文表图，缩到单栏检查阅读顺序。|2
`);
const layouts={
 "convergence": [
  {
   "id": "focus",
   "name": "阶梯局部放大",
   "look": "以水平平台与竖直跳变连接，末端用同色字直标，右图放大尾端的接近区。",
   "file": "convergence-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "左右阶梯对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。左右等宽的阶梯线保留细小平台，末端不加点，颜色顺序跨面板一致。",
   "file": "convergence-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "line": [
  {
   "id": "focus",
   "name": "端标与局部窗",
   "look": "空心圆和方点间隔出现，最右侧以同色字作末端直标，局部窗突出尾段走势。",
   "file": "line-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双栏点线",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。每栏两组点线以空心圆和方形标记区分，横轴基线保持齐平。",
   "file": "line-plate.png",
   "type": "美赛",
   "label": "2024-E-2413552 · Outstanding Winner · PDF p.22 · Fig. 9",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/ydchen0806/24ICM_E_O_Award_Paper_code/blob/8194d982ff80891d61f7773bf69502c6131db8aa/ICM_E_2024_cyd.pdf#page=22",
   "credit": "Sustainability Study of the Property Insurance Industry Under Extreme Weather Conditions\n版式借鉴：两组敏感性曲线横向分面并列。模拟数据重绘，非原图。"
  },
  {
   "label": "Kkkakania/matlab-scientific-figures",
   "source": "https://github.com/Kkkakania/matlab-scientific-figures/blob/main/gallery/stacked_time_series.png",
   "credit": "MIT · gallery/stacked_time_series.png",
   "license": "matlab-scientific-figures",
   "type": "GitHub",
   "id": "mat6",
   "name": "三层共轴折线",
   "look": "画布横向展开，三个窄幅面板上下紧贴。只在最下方留横轴刻度，各层左侧独立数值刻度，短标题居中，线条轻细。",
   "file": "mat6.png",
   "palette": [
    "#8A8A8A",
    "#B8B8B8",
    "#E6B85C",
    "#5C5C5C",
    "#B8CFE6"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/pgfplots-function/sin_cos_functions.png",
   "credit": "MIT · pgfplots-function/sin_cos_functions.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe24",
   "name": "右侧公式图例",
   "look": "低矮横幅给周期曲线留足空间，四边细框，曲线连续无点标。右侧独立图例以等长线段配衬线数学文字，宽度随文字伸展。",
   "file": "awe24.png",
   "palette": [
    "#A1A1A1",
    "#CFCFCF",
    "#A1CFE6",
    "#E67373",
    "#5C5CE6"
   ]
  },
  {
   "label": "Nature · Bi et al. (2023) · Fig. 2",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10356604/figure/Fig2/",
   "credit": "Accurate medium-range global weather forecasting with 3D neural networks\n© The Author(s) 2023 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc10356604-2",
   "name": "双层指标矩阵",
   "look": "将已有多组曲线按指标分成两大片，每片两行五列，顶部共享图例。小图外框轻薄，变量缩写嵌入左上角，列间留刻度宽度。",
   "file": "PMC10356604-2.jpg",
   "palette": [
    "#B8B8B8",
    "#FDB8B8",
    "#B8B8FD",
    "#8A8A8A",
    "#B88AB8"
   ]
  },
  {
   "label": "Nature · Bi et al. (2023) · Fig. 5",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10356604/figure/Fig5/",
   "credit": "Accurate medium-range global weather forecasting with 3D neural networks\n© The Author(s) 2023 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc10356604-5",
   "name": "分组曲线墙",
   "look": "多个细框坐标区按五列三行等宽排列，只在外缘保留共享轴标题。少量对比线共用顶部图例，小写面板序号紧靠左上角。",
   "file": "PMC10356604-5.jpg",
   "palette": [
    "#B8B8B8",
    "#E6B8B8",
    "#E6CFE6",
    "#8A8A8A",
    "#E68A8A"
   ]
  }
 ],
 "learning": [
  {
   "id": "focus",
   "name": "尾段细节窗",
   "look": "上下两条向中间靠拢的轨迹用不同空心点形，右侧独立小窗保留尾部间距。",
   "file": "learning-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "横向学习剖面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。每栏并排呈现两条细点线，留出上方空间，网格仅沿水平方向。",
   "file": "learning-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "roc": [
  {
   "id": "focus",
   "name": "阈值标记与小窗",
   "look": "曲线实虚相间，已有关键点以白色细边描出。对角线用低对比点线，小窗放大靠右区域。",
   "file": "roc-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双栏判别曲线",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。各栏用实虚线区分，斜向参考虚线压在底层，轴范围和留白统一。",
   "file": "roc-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "pr": [
  {
   "id": "focus",
   "name": "实虚线与细节窗",
   "look": "两条曲线用实线和短虚线区分，已有关键点加白边，局部窗与主图的线型保持一致。",
   "file": "pr-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "并列折线剖面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。顶部高值区预留余量，每栏用实线和短虚线对应两组曲线，线条不填色。",
   "file": "pr-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "ecdf": [
  {
   "id": "focus",
   "name": "阶梯窗口",
   "look": "阶梯拐角利落，线段不加点，局部窗保留主图颜色与笔画。",
   "file": "ecdf-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "阶梯分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。左右阶梯轨迹细而密，统一刻度位置，不使用填充或厚边框。",
   "file": "ecdf-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "calibration": [
  {
   "id": "focus",
   "name": "节点近景",
   "look": "实虚折线配同色圆点，已有重点点位加白边，局部窗单独展示节点间距。",
   "file": "calibration-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "可靠性双栏",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。浅色斜虚线衬托实虚两组轨迹，各组圆点大小统一。",
   "file": "calibration-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "acf": [
  {
   "id": "focus",
   "name": "空心棒与侧注",
   "look": "正负两侧用青红空心端点和细竖线区分，零线清楚，图例纵向独立排列。",
   "file": "acf-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双色脉冲柱",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。正负竖柱分别从中轴伸向上下两侧，柱间留窄缝，双栏基线等高。",
   "file": "acf-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "bump": [
  {
   "id": "focus",
   "name": "单线聚焦",
   "look": "仅重点轨迹高饱和，其他轨迹压成灰色，节点实心，终点用字母直标。",
   "file": "bump-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "彩色名次分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。各组以稳定色和实心圆点贯穿，右边为终点标签留出窄列。",
   "file": "bump-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "fan": [
  {
   "id": "focus",
   "name": "模拟路径叠带",
   "look": "浅色发丝状轨迹铺底，中心深线覆盖多层半透明扇面，图例移至右侧。",
   "file": "fan-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "分面扇带叠点",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。嵌套区间由外向内递深，已有点位用橙色小圆点置于带面上层。",
   "file": "fan-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "band": [
  {
   "id": "focus",
   "name": "轨迹云与色带",
   "look": "极细浅线群作为背景，半透明单层带包围深色中线，右侧用短线样本作图例。",
   "file": "band-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "带状点线双栏",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。浅青带无描边，深色中线与橙色观测点分层，两个面板顶部齐平。",
   "file": "band-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Nature Communications · Bourhis et al. (2025) · Fig. 1",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12398571/figure/Fig1/",
   "credit": "Trait mediation explains decadal distributional shifts for a wide range of insect taxa\n© The Author(s) 2025 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc12398571-1",
   "name": "主次分区带状图",
   "look": "左侧多幅窄间距时序图组成主矩阵，右侧单列用竖线分隔。色带半透明，细线保持可见，图例占用空置面板。",
   "file": "PMC12398571-1.jpg",
   "palette": [
    "#E6CFB8",
    "#B8B8B8",
    "#8A8A8A",
    "#E6A1B8",
    "#E6CFE6"
   ]
  },
  {
   "label": "Nature Communications · Bourhis et al. (2025) · Fig. 2",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12398571/figure/Fig2/",
   "credit": "Trait mediation explains decadal distributional shifts for a wide range of insect taxa\n© The Author(s) 2025 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc12398571-2",
   "name": "三栏趋势对照",
   "look": "横向三栏，后两栏上下拆分。半透明区间包围点线轨迹，水平虚线弱化，图例压在首幅左上角。",
   "file": "PMC12398571-2.jpg",
   "palette": [
    "#B8B8B8",
    "#E6CFCF",
    "#E6CFA1",
    "#8A8A8A",
    "#B8B8E6"
   ]
  }
 ],
 "stack": [
  {
   "id": "focus",
   "name": "流河式构图",
   "look": "已有流河图层以起伏的中部为视觉重心，色带之间用细白线分隔，右侧纵排图例。",
   "file": "stack-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "堆积分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。分量各占一层，填色饱满，交界处保留极细浅色边线。",
   "file": "stack-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "scatter": [
  {
   "id": "focus",
   "name": "双边缘直方图",
   "look": "主图用小号半透明实心点，顶边与右边分别贴深蓝和朱红窄柱，主图保留浅横网格。",
   "file": "scatter-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "空心点对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。每栏独立一色，散点空心且保持低透明度，轮廓交叠显示疏密。",
   "file": "scatter-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Kkkakania/matlab-scientific-figures",
   "source": "https://github.com/Kkkakania/matlab-scientific-figures/blob/main/gallery/contour_scatter.png",
   "credit": "MIT · gallery/contour_scatter.png",
   "license": "matlab-scientific-figures",
   "type": "GitHub",
   "id": "mat4",
   "name": "散点叠印密度线",
   "look": "极浅蓝底，灰蓝散点作为纹理层。已有等密度线由浅至深逐圈收紧，最深处保留细节，纵向窄色标放在右侧。",
   "file": "mat4.png",
   "palette": [
    "#B8CFE6",
    "#A1A1A1",
    "#5C8AA1",
    "#8AB8CF",
    "#5C5C5C"
   ]
  },
  {
   "label": "AndreyChurkin/BeautifulFigures",
   "source": "https://github.com/AndreyChurkin/BeautifulFigures/blob/main/beautiful_figure_example_python_for_readme.png",
   "credit": "MIT · beautiful_figure_example_python_for_readme.png",
   "license": "BeautifulFigures",
   "type": "GitHub",
   "id": "bea1",
   "name": "交叉拟合与直标",
   "look": "近方形细框，点径小而实，斜向参考虚线极淡。不同组的引导文字靠近相应线段，用同色细点线连接，留出空白角落。",
   "file": "Bea1.png",
   "palette": [
    "#B8B8B8",
    "#5CA1A1",
    "#8A5CA1",
    "#8AB8B8",
    "#A18AB8"
   ]
  }
 ],
 "parity": [
  {
   "id": "focus",
   "name": "等比散点与边缘图",
   "look": "主体坐标保持方形，斜虚线贯穿，顶边直方图与右边直方图贴齐相应刻度。",
   "file": "parity-focus.png",
   "type": "美赛",
   "label": "2026-D-2608869 · Finalist · PDF p.13 · Fig. 7",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/WeiLai-OpsFin/comap-icm-2026-d-finalist-wnba-team-valuation-model/blob/3efa32aa320bbab0569f89a5e080cee2b60b5ea2/docs/2608869.pdf#page=13",
   "credit": "From Wins to Worth: A Quantitative Model of Performance, Attendance, Revenue, and Valuation for Sports Teams\n版式借鉴：主散点图的上方与右侧紧贴边缘直方图。模拟数据重绘，非原图。"
  },
  {
   "id": "plate",
   "name": "双栏一致性图",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。两个方形坐标并排，空心点与对角虚线保持视觉分离，边界对齐。",
   "file": "parity-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "hexbin": [
  {
   "id": "focus",
   "name": "六边格与边缘图",
   "look": "主区为白缝六边形，由浅青至深蓝。上方和右侧柱形分布与主轴对齐。",
   "file": "hexbin-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双栏蜂窝",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。小型六边形相互紧贴，保留细白边，低密度区贴近白色背景。",
   "file": "hexbin-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "bubble": [
  {
   "id": "focus",
   "name": "气泡与边缘分布",
   "look": "大小不同的半透明气泡叠加在主区，顶边深蓝柱和右侧橙柱各占一窄条。",
   "file": "bubble-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "空心气泡分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。使用同宽细轮廓的空心气泡，重叠处保持透明，每栏以单色贯穿。",
   "file": "bubble-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "clusters": [
  {
   "id": "focus",
   "name": "簇群边缘图",
   "look": "点云采用三组透明色，重叠处自然叠印，边缘柱统一为低干扰单色。",
   "file": "clusters-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "三色簇群对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。各面板点径保持小且一致，簇群跨面板同色，重叠区降低不透明度。",
   "file": "clusters-plate.png",
   "type": "美赛",
   "label": "2025-C-2510006 · Outstanding Winner · PDF p.7 · Fig. 2",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/Nahuyiur/2025-MCM-ICM-Problem-C/blob/f0b6ea4a848842327f640c7e0a0fc96a5b7dd43e/papers/2025%20MCM%20Problem%20C%20paper%28Outstanding%20Winner%29.pdf#page=7",
   "credit": "2028 LA Olympics: Who Will Dominate the Medal Count?\n版式借鉴：按簇分色的平面投影，重绘版扩展为两栏。模拟数据重绘，非原图。"
  }
 ],
 "residual": [
  {
   "id": "focus",
   "name": "残差与边缘图",
   "look": "浅青点群横向铺开，中间零线用朱红强调，上方与右侧分别放置窄柱。",
   "file": "residual-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "空心残差分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。散点用半透明空心轮廓，零参考线置于点群下方，左右栏以色相区分。",
   "file": "residual-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "shap": [
  {
   "id": "focus",
   "name": "蜂群与侧栏条形",
   "look": "彩色点群占左侧约三分之二，右侧为同排窄条，零线贯穿点群。",
   "file": "shap-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "密度轮廓与条形",
   "look": "左侧用轻透双侧轮廓和小圆点标记，右侧保留等距的同排条形。",
   "file": "shap-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "bar": [
  {
   "id": "focus",
   "name": "棒棒糖直标",
   "look": "细横线末端用实心圆点定位，最大项用暖色强调，数值贴在点的右侧。",
   "file": "bar-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "灰阶重点柱",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。柱体灰色铺底，末柱单独着色，双栏重点颜色分开，端点不用额外描边。",
   "file": "bar-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/data-visualization/performance_bar.png",
   "credit": "MIT · data-visualization/performance_bar.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe37",
   "name": "镜像小倍图",
   "look": "两行多列卡片共享顶部色标，每组从中间向左右延伸。浅色横条紧凑排列，组名留在边缘，面板之间保持统一间距。",
   "file": "awe37.png",
   "palette": [
    "#CFE6CF",
    "#B8B8B8",
    "#B8B8E6",
    "#E6B8B8",
    "#FDE6CF"
   ]
  }
 ],
 "tornado": [
  {
   "id": "focus",
   "name": "左右发散横条",
   "look": "深色中轴两侧伸展红青横条，末端文字右移，留半行间隔。",
   "file": "tornado-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "发散双栏",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。各栏设独立中轴，左右使用稳定双色；横条与类别标签逐行齐平。",
   "file": "tornado-plate.png",
   "type": "美赛",
   "label": "2026-D-2608869 · Finalist · PDF p.22 · Fig. 11",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/WeiLai-OpsFin/comap-icm-2026-d-finalist-wnba-team-valuation-model/blob/3efa32aa320bbab0569f89a5e080cee2b60b5ea2/docs/2608869.pdf#page=22",
   "credit": "From Wins to Worth: A Quantitative Model of Performance, Attendance, Revenue, and Valuation for Sports Teams\n版式借鉴：双栏分别用左右发散条呈现敏感性。模拟数据重绘，非原图。"
  }
 ],
 "interval": [
  {
   "id": "focus",
   "name": "条纹森林图",
   "look": "隔行铺淡灰底，区间为细黑横线，菱形点估计置于上层，右留数字列。",
   "file": "interval-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "竖向区间对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。用纤细竖线和菱形端标，每栏按相同水平间距排开。",
   "file": "interval-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Nature Communications · Bourhis et al. (2025) · Fig. 4",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12398571/figure/Fig4/",
   "credit": "Trait mediation explains decadal distributional shifts for a wide range of insect taxa\n© The Author(s) 2025 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc12398571-4",
   "name": "分栏森林图",
   "look": "纵向密排共享行标签，三列区间图对齐，顶部浅灰标题条，各列中心线为细虚线。线段用颜色与透明度分层，图例悬在右侧。",
   "file": "PMC12398571-4.jpg",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#E6CFCF",
    "#B8B8E6",
    "#E68AB8"
   ]
  }
 ],
 "paired": [
  {
   "id": "focus",
   "name": "条纹哑铃图",
   "look": "隔行浅灰底，青橙双端点用细横线连接，数值在最右独立成列。",
   "file": "paired-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "竖式配对点",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。竖直连线两端用青色菱形和橙色圆点，轴下名称逐一对齐。",
   "file": "paired-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "njudd/ggrain",
   "source": "https://github.com/njudd/ggrain/blob/main/inst/git_pics/time_group_cov_vin.png",
   "credit": "MIT · inst/git_pics/time_group_cov_vin.png",
   "license": "ggrain",
   "type": "GitHub",
   "id": "ggr10",
   "name": "配对雨云",
   "look": "左右两端半云向外展开，中心留给低透明度配对线，各组窄箱沿竖直方向排列。右侧分类色块与连续色条分层对齐。",
   "file": "ggr10.png",
   "palette": [
    "#CFCFCF",
    "#45A1FD",
    "#FDA12E",
    "#CF8A2E",
    "#A1A1A1"
   ]
  }
 ],
 "gantt": [
  {
   "id": "focus",
   "name": "工序接续",
   "look": "横条分为长短双色段，细小下箭头穿过行间空白，纵向依次错开。",
   "file": "gantt-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "排程双栏",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。每栏用短间隔隔开双色时间块，不描边，任务行距统一。",
   "file": "gantt-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "rolling": [
  {
   "id": "focus",
   "name": "阶梯时间轴",
   "look": "横向长条在末端留一道白缝接入短色块，行间用小箭头标示已有衔接。",
   "file": "rolling-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "扩窗与滑窗",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。左栏各条左对齐，右栏斜向错列。两栏保持相同的条高、留白和阶段配色。",
   "file": "rolling-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/pgfplots-function/forecasting.png",
   "credit": "MIT · pgfplots-function/forecasting.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe25",
   "name": "时间窗点阵",
   "look": "离散时间位置以等距圆点呈现，各行向右错动，圆点采用轻描边和淡色填充，轴下的符号标签与点中心对齐。",
   "file": "awe25.png",
   "palette": [
    "#73CFE6",
    "#B8B8B8",
    "#E6A1A1",
    "#8A8A8A",
    "#5CA1B8"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/Framework/rolling_prediction.png",
   "credit": "MIT · Framework/rolling_prediction.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe28",
   "name": "矩阵与序列联排",
   "look": "多个阶段上下堆叠，左列为紧凑网格，右列为同高的序列小图。局部强调框颜色跨列呼应，阶段间以窄白带分隔。",
   "file": "awe28.png",
   "palette": [
    "#CFFDCF",
    "#B8CFB8",
    "#A1A1A1",
    "#E6B8B8",
    "#CFCFFD"
   ]
  }
 ],
 "waterfall": [
  {
   "id": "focus",
   "name": "横式悬浮条",
   "look": "各条横向悬浮，起止位置接续，底部深蓝汇总条压住画面。",
   "file": "waterfall-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "立柱分栏",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。正负贡献用青橙悬浮柱，收尾用深蓝实柱，两栏类别标签居中。",
   "file": "waterfall-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Kkkakania/matlab-scientific-figures",
   "source": "https://github.com/Kkkakania/matlab-scientific-figures/blob/main/gallery/waterfall_chart.png",
   "credit": "MIT · gallery/waterfall_chart.png",
   "license": "matlab-scientific-figures",
   "type": "GitHub",
   "id": "mat8",
   "name": "顶边增量标注",
   "look": "接续柱之间留出半柱间隙，深色柱压住首尾，变化柱用两种较亮颜色，细横线衔接台阶，数字置于柱顶。",
   "file": "mat8.png",
   "palette": [
    "#002E5C",
    "#8A8A8A",
    "#CFCFCF",
    "#E6A117",
    "#5C5C5C"
   ]
  }
 ],
 "parallel": [
  {
   "id": "focus",
   "name": "单轨强调",
   "look": "灰色低透明线网铺底，聚焦轨迹加粗着色，各轴交点配实心圆点。",
   "file": "parallel-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "重点轨迹分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。两栏各有浅灰线网，重点曲线分别用冷暖色突出，平行竖轴淡化。",
   "file": "parallel-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Kkkakania/matlab-scientific-figures",
   "source": "https://github.com/Kkkakania/matlab-scientific-figures/blob/main/gallery/parallel_coordinates.png",
   "credit": "MIT · gallery/parallel_coordinates.png",
   "license": "matlab-scientific-figures",
   "type": "GitHub",
   "id": "mat7",
   "name": "底栏节点图例",
   "look": "宽幅压低纵向高度，竖轴以浅色细线贯穿。折线在轴交点压上小圆点，轴名斜排，图例在下方横向居中。",
   "file": "mat7.png",
   "palette": [
    "#8A8A8A",
    "#B8B8B8",
    "#8AB8B8",
    "#5C5C5C",
    "#178A73"
   ]
  }
 ],
 "pareto": [
  {
   "id": "focus",
   "name": "前沿阶梯与编号",
   "look": "候选点淡灰，前沿点以细阶梯相连，关键点旁少量短编号直接标注。",
   "file": "pareto-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "前沿对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。浅色背景点低对比，前沿用颜色和较大点径强调，两个面板使用不同主色。",
   "file": "pareto-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "violin": [
  {
   "id": "focus",
   "name": "横向雨云",
   "look": "上半幅着色密度，沿基线贴窄箱体，下半幅错落细点，组间用细横线分开。",
   "file": "violin-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "竖向半云",
   "look": "每列左侧为细点带，中部窄箱，右侧半小提琴轮廓；各列对齐底部。",
   "file": "violin-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "njudd/ggrain",
   "source": "https://github.com/njudd/ggrain/blob/main/inst/git_pics/basic_rain.png",
   "credit": "MIT · inst/git_pics/basic_rain.png",
   "license": "ggrain",
   "type": "GitHub",
   "id": "ggr9",
   "name": "半云与点列",
   "look": "一侧密度填色，另一侧为疏密自然的小黑点，中线贴窄箱体。并排面板宽度一致，组间留出一整个点列的空隙。",
   "file": "ggr9.png",
   "palette": [
    "#B8B8B8",
    "#E6B8B8",
    "#73B8CF",
    "#8A8A8A",
    "#A1CFFD"
   ]
  },
  {
   "label": "YukiSakai1209/Raincloud-plot-modern",
   "source": "https://github.com/YukiSakai1209/Raincloud-plot-modern/blob/master/outputs/fixed/comprehensive_fixed.png",
   "credit": "MIT · outputs/fixed/comprehensive_fixed.png",
   "license": "Raincloud-plot-modern",
   "type": "GitHub",
   "id": "rai0",
   "name": "连线雨云",
   "look": "半透明密度、细点与窄箱在组中心两侧错位。已有汇总轨迹以深色折线贯穿，图例收在左上，边缘刻度朝内。",
   "file": "Rai0.png",
   "palette": [
    "#A1A1A1",
    "#E6A1A1",
    "#CFCFCF",
    "#5C5C5C",
    "#8AA1CF"
   ]
  },
  {
   "label": "Nature Communications · Waldock et al. (2024) · Fig. 3",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11473693/figure/Fig3/",
   "credit": "Deconstructing the geography of human impacts on species’ natural distribution\n© The Author(s) 2024 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc11473693-3",
   "name": "横向密度与分类点",
   "look": "灰色对称密度在横向展开，叠加不同颜色并带黑边的小点。竖直零线细黑，组标签靠左，图例单独放在最右侧。",
   "file": "PMC11473693-3.jpg",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#000000",
    "#5C5C5C",
    "#2E2E2E"
   ]
  }
 ],
 "box": [
  {
   "id": "focus",
   "name": "卧式箱体叠点",
   "look": "横向细箱夹在单侧密度与半透明散点之间，密度柔和，箱线深色清晰。",
   "file": "box-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "竖式云箱",
   "look": "细竖箱两侧分别铺点云与单边密度，箱体边缘与须线均保持纤细。",
   "file": "box-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "YukiSakai1209/Raincloud-plot-modern",
   "source": "https://github.com/YukiSakai1209/Raincloud-plot-modern/blob/master/outputs/fixed/legend_fix.png",
   "credit": "MIT · outputs/fixed/legend_fix.png",
   "license": "Raincloud-plot-modern",
   "type": "GitHub",
   "id": "rai2",
   "name": "半云嵌套箱线",
   "look": "一组内两种窄箱紧靠，箱体用淡色，外侧只展开半边密度。点标记细小并降低透明度，图例在顶部横向平排。",
   "file": "Rai2.png",
   "palette": [
    "#A1A1A1",
    "#8AB8CF",
    "#FDB88A",
    "#CFCFCF",
    "#FDCFB8"
   ]
  },
  {
   "label": "Nature Communications · Waldock et al. (2024) · Fig. 5",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11473693/figure/Fig5/",
   "credit": "Deconstructing the geography of human impacts on species’ natural distribution\n© The Author(s) 2024 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc11473693-5",
   "name": "三联箱体叠点",
   "look": "三幅窄图并排共享类别顺序，箱体轮廓灰黑且窄，原始点以带黑边的小色点叠在中心附近，底部标签旋转避让。",
   "file": "PMC11473693-5.jpg",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#171717",
    "#735C8A",
    "#8AB88A"
   ]
  }
 ],
 "ridge": [
  {
   "id": "focus",
   "name": "等距山峰线",
   "look": "各组只用彩色密度外轮廓，底部有极细灰线和实心标记，峰间留白。",
   "file": "ridge-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "直立密度脊",
   "look": "各组改为并排竖向展开的单侧密度，另一侧为小点，中心保留极细箱线。",
   "file": "ridge-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "hist": [
  {
   "id": "focus",
   "name": "密度曲线与地毯点",
   "look": "半透明直方柱配深色光滑轮廓，轴底密集短竖线与柱形使用同一基线。",
   "file": "hist-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "阶梯直方分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。仅保留直方阶梯外轮廓，叠加深色平滑线，左右栏以不同色描边。",
   "file": "hist-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "correlation": [
  {
   "id": "focus",
   "name": "气泡相关矩阵",
   "look": "完整矩阵使用细边圆点，冷暖发散色与圆面积配合，行列等距，网格隐去。",
   "file": "correlation-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "描边矩阵对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。每个格子紧贴相邻格，已有重点格用深色空心框，双栏矩阵标签位置一致。",
   "file": "correlation-plate.png",
   "type": "美赛",
   "label": "2024-C-2416613 · Finalist · PDF p.8 · Fig. 3",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/WiserZhou/MM-LSTM/blob/2d12a04a907b6f3c9206b68871cb3e06c8fc5f50/%E7%BE%8E%E8%B5%9BF.pdf#page=8",
   "credit": "MM-LSTM: A Momentum LSTM Model for Tennis Match Prediction and Analysis\n版式借鉴：密排方阵与两侧变量名，重绘版增加对照栏。模拟数据重绘，非原图。"
  },
  {
   "label": "Kkkakania/matlab-scientific-figures",
   "source": "https://github.com/Kkkakania/matlab-scientific-figures/blob/main/gallery/double_triangle_heatmap.png",
   "credit": "MIT · gallery/double_triangle_heatmap.png",
   "license": "matlab-scientific-figures",
   "type": "GitHub",
   "id": "mat11",
   "name": "双三角色块",
   "look": "矩阵按格内对角线拆成两块三角形，各自使用独立冷暖层级，标签沿左边和底边对齐，右侧留窄色条。仅在已有双层信息时使用分割格。",
   "file": "mat11.png",
   "palette": [
    "#A12E2E",
    "#A1B8CF",
    "#CF8A5C",
    "#E6CFB8",
    "#CFCFE6"
   ]
  }
 ],
 "confusion": [
  {
   "id": "focus",
   "name": "数字气泡矩阵",
   "look": "圆面积与色深体现已有强弱，格内数字居中，深色圆内使用浅字。",
   "file": "confusion-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "类别矩阵并列",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。矩阵无格缝，深色主对角配浅字，非对角用深色小数字。",
   "file": "confusion-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "heatmap": [
  {
   "id": "focus",
   "name": "点阵热图",
   "look": "用带细轮廓的大小圆点替代实心方格，零散白区与彩色点群形成对比。",
   "file": "heatmap-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "框选双热图",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。冷暖色块连续铺满，已有重点格以深色矩形描边，左右矩阵对齐。",
   "file": "heatmap-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Nature · Bi et al. (2023) · Fig. 3",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10356604/figure/Fig3/",
   "credit": "Accurate medium-range global weather forecasting with 3D neural networks\n© The Author(s) 2023 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc10356604-3",
   "name": "栅格影像联排",
   "look": "三列并排，四行上下对齐，深色连续栅格无边框，每行右侧独立窄色条，标题紧贴图顶，行内几乎不留空隙。",
   "file": "PMC10356604-3.jpg",
   "palette": [
    "#2E5C8A",
    "#452E73",
    "#B8B8B8",
    "#2EA173",
    "#45005C"
   ]
  },
  {
   "label": "Nature Communications · Bourhis et al. (2025) · Fig. 3",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12398571/figure/Fig3/",
   "credit": "Trait mediation explains decadal distributional shifts for a wide range of insect taxa\n© The Author(s) 2025 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc12398571-3",
   "name": "描边强调矩阵",
   "look": "扁宽色块矩阵，底色以中性白过渡，重点格用不同粗细的深色外框。列标签斜排，右侧分开放置连续色标和线宽示例。",
   "file": "PMC12398571-3.jpg",
   "palette": [
    "#B8B8B8",
    "#FDCFCF",
    "#B8B8E6",
    "#8A8A8A",
    "#FDB8A1"
   ]
  }
 ],
 "calendar": [
  {
   "id": "focus",
   "name": "时段气泡阵列",
   "look": "横向密排的圆点分成等高七行，横轴标签稀疏，行名靠左，保留点间白隙。",
   "file": "calendar-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "时段色块分栏",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。窄长格子连续成行，少量深色外框突出已有重点区域，刻度短小。",
   "file": "calendar-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "contour": [
  {
   "id": "focus",
   "name": "线刻等高图",
   "look": "只保留彩色细等值线，线内数字顺切线方向嵌入，空白处不铺底色。",
   "file": "contour-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "色阶等高面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。冷暖阶梯色面上叠加深色极细等高线，面板首尾刻度齐平。",
   "file": "contour-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "surface": [
  {
   "id": "focus",
   "name": "线框与平面投影",
   "look": "青色开放网格保留透视感，底部等高线投影使用发散色，背板降低对比。",
   "file": "surface-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双视窗线框",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。两个相同视角的透视框并排，曲面只用均匀经纬网线，每栏单色。",
   "file": "surface-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/pgfplots-function/bilognormal_pdf.png",
   "credit": "MIT · pgfplots-function/bilognormal_pdf.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe19",
   "name": "细网格山峰",
   "look": "浅灰三面坐标框，斜俯视角，曲面从米白过渡到暖橙，极细网线只留下纹理，右侧色条与图体垂直对齐。",
   "file": "awe19.png",
   "palette": [
    "#CFCFCF",
    "#E6B8A1",
    "#A1A1A1",
    "#E6A173",
    "#CF7345"
   ]
  }
 ],
 "stream": [
  {
   "id": "focus",
   "name": "矢量叠流线",
   "look": "纤细青色流线上方叠放间距均一的橙色小箭头，保留行列感。",
   "file": "stream-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "底纹流场",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。浅色渐变底面叠细深色流线，方向箭头小而清楚，两栏边界对应。",
   "file": "stream-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "coverage": [
  {
   "id": "focus",
   "name": "归属射线图",
   "look": "半透明服务圆用不同颜色的短虚线描边，已有关联以极细放射线汇入中心十字，普通点小且深。",
   "file": "coverage-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "覆盖情景并排",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。相同尺度的两个平面并排，各用一种半透明填色和实线边界。中心十字带白边，背景点浅灰。",
   "file": "coverage-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "voronoi": [
  {
   "id": "focus",
   "name": "邻接线叠图",
   "look": "白底细黑边绘制不规则单元，已有邻接边用橙色点线轻描，中心点用小实心标记。",
   "file": "voronoi-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "色块分区对照",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。不规则区域以浅深青色区分，白色边界窄而锐利，点位深色置顶。",
   "file": "voronoi-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "route": [
  {
   "id": "focus",
   "name": "编号弧线",
   "look": "点内白色短编号，弧线以相同曲率连接，细小箭头收在点缘，保持坐标比例。",
   "file": "route-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双栏折线路线",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。两栏各用一种单色折线箭头，节点为实色编号圆，边缘保留空白。",
   "file": "route-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/norms/manhattan_distance.png",
   "credit": "MIT · norms/manhattan_distance.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe38",
   "name": "网格街区示意",
   "look": "宽浅灰正交线铺底，深色折线路径叠在上方，另一路径用浅紫回应，点位采用空心圆，数学标注沿线段外侧布置。",
   "file": "awe38.png",
   "palette": [
    "#CFCFCF",
    "#A1A1E6",
    "#8A8A8A",
    "#000000",
    "#5C5C5C"
   ]
  },
  {
   "label": "Nature · Bi et al. (2023) · Fig. 4",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10356604/figure/Fig4/",
   "credit": "Accurate medium-range global weather forecasting with 3D neural networks\n© The Author(s) 2023 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc10356604-4",
   "name": "路线与曲线并置",
   "look": "横向三联，前两幅地图等高，路径用细线加点。末幅白底折线图保留独立坐标，标记样式跨面板呼应，图例嵌入空白角。",
   "file": "PMC10356604-4.jpg",
   "palette": [
    "#00FDFD",
    "#FD7345",
    "#B8B8B8",
    "#45CFCF",
    "#17CFCF"
   ]
  }
 ],
 "tree": [
  {
   "id": "focus",
   "name": "横向树枝",
   "look": "树干朝左，叶端标签在右侧行列齐整，支路为细直角线。",
   "file": "tree-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "并列聚类树",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。两个竖向树状面板对齐底边，主干深色，细分支以色彩区分。",
   "file": "tree-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "network": [
  {
   "id": "focus",
   "name": "基线弧图",
   "look": "把节点等距放在水平基线上方，跨越弧线随跨度抬升，按节点色着浅色半透明边。",
   "file": "network-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "双圆弦图",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。各面板节点沿圆周均匀排列，弦向中心内弯，端点圆带白边。",
   "file": "network-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/Framework/circulant_graph_degree_2.png",
   "credit": "MIT · Framework/circulant_graph_degree_2.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe12",
   "name": "椭圆链与跨弧",
   "look": "以淡粉椭圆为节点，数学符号居中。相邻连线从上方拱起，长跨边从下方绕行，轮廓统一为黑色细线。",
   "file": "awe12.png",
   "palette": [
    "#8A8A8A",
    "#B8B8B8",
    "#E6CFCF",
    "#5C5C5C",
    "#452E2E"
   ]
  }
 ],
 "rose": [
  {
   "id": "focus",
   "name": "极径折线叠扇",
   "look": "扇区以连续色带填充，端部以暖色细线和圆点勾出轮廓，方位字外置。",
   "file": "rose-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "极坐标分面",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。双圆并列，单色扇形间保留白隙，同心网格淡化，方位字与圆周等距。",
   "file": "rose-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "radar": [
  {
   "id": "focus",
   "name": "顶点数值雷达",
   "look": "单个淡紫轮廓置于画布中央，实心顶点，数值贴着顶点向外微移，轴标靠外圈。",
   "file": "radar-focus.png",
   "type": "美赛",
   "label": "2024-E-2413552 · Outstanding Winner · PDF p.21 · Fig. 8",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/ydchen0806/24ICM_E_O_Award_Paper_code/blob/8194d982ff80891d61f7773bf69502c6131db8aa/ICM_E_2024_cyd.pdf#page=21",
   "credit": "Sustainability Study of the Property Insurance Industry Under Extreme Weather Conditions\n版式借鉴：单个半透明多边形与外沿标记。模拟数据重绘，非原图。"
  },
  {
   "id": "plate",
   "name": "拆分雷达",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。每个对象独占一个极坐标面板，左右轮廓用冷暖色分开，同心网和轴向完全对齐。",
   "file": "radar-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "ternary": [
  {
   "id": "focus",
   "name": "三角蜂窝",
   "look": "三角边框内铺小六边形密度，已有重点位置用暖色星形突出，顶点文字外置。",
   "file": "ternary-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "三元双面板",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。左右两个等比例三角形用相同连续色阶，小六边格间留白，顶点标注位置固定。",
   "file": "ternary-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "neural": [
  {
   "id": "focus",
   "name": "镜像节点层",
   "look": "各层节点竖直等距排列，层间浅灰细线从后方穿过，层下放短标签，中心窄、两端展开。",
   "file": "neural-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "模块与跨层弧",
   "look": "浅填色圆角框沿中轴横排，上方跨层连接拱起，短标签悬在弧顶。",
   "file": "neural-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "fraserlove/nntikz",
   "source": "https://github.com/fraserlove/nntikz/blob/main/assets/feedforward/dropout.png",
   "credit": "MIT · assets/feedforward/dropout.png",
   "license": "nntikz",
   "type": "GitHub",
   "id": "nnt2",
   "name": "虚实节点对照",
   "look": "竖直等距排层，实线圆和虚线圆并列，实连线止于圆周。层外细虚线包围，数学符号置顶。",
   "file": "nnt2.png",
   "palette": [
    "#737373",
    "#B8B8B8",
    "#454545",
    "#000000"
   ]
  },
  {
   "label": "fraserlove/nntikz",
   "source": "https://github.com/fraserlove/nntikz/blob/main/assets/generative/autoencoder.png",
   "credit": "MIT · assets/generative/autoencoder.png",
   "license": "nntikz",
   "type": "GitHub",
   "id": "nnt20",
   "name": "对称瓶颈",
   "look": "两侧密、中部窄的对称布局，浅灰实心节点突出中心。下方用成对大括号收拢子模块，黑色箭头保持同样大小。",
   "file": "nnt20.png",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#5C5C5C",
    "#2E2E2E",
    "#000000"
   ]
  },
  {
   "label": "fraserlove/nntikz",
   "source": "https://github.com/fraserlove/nntikz/blob/main/assets/recurrent/rnn.png",
   "credit": "MIT · assets/recurrent/rnn.png",
   "license": "nntikz",
   "type": "GitHub",
   "id": "nnt7",
   "name": "循环展开",
   "look": "循环单元与展开序列共用同一水平中线，圆和方框区分层次，黑白细箭头，输入输出对齐到上下两条基线。",
   "file": "nnt7.png",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#5C5C5C",
    "#2E2E2E",
    "#000000"
   ]
  },
  {
   "label": "fraserlove/nntikz",
   "source": "https://github.com/fraserlove/nntikz/blob/main/assets/transformer/transformer.png",
   "credit": "MIT · assets/transformer/transformer.png",
   "license": "nntikz",
   "type": "GitHub",
   "id": "nnt15",
   "name": "双塔堆叠",
   "look": "两列模块一高一低，子层用圆角窄框堆叠。残差线沿外边绕行，输入与输出分置纵向两端。",
   "file": "nnt15.png",
   "palette": [
    "#737373",
    "#B8B8B8",
    "#454545",
    "#171717"
   ]
  },
  {
   "label": "Nature · Bi et al. (2023) · Fig. 1",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10356604/figure/Fig1/",
   "credit": "Accurate medium-range global weather forecasting with 3D neural networks\n© The Author(s) 2023 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc10356604-1",
   "name": "立体层组与时间链",
   "look": "上下两幅共享宽度，上部以斜投影薄片配合中心网络框，左右输入输出垂直对齐。下部横向串接浅蓝色时间块，面板字母在左上角。",
   "file": "PMC10356604-1.jpg",
   "palette": [
    "#B8CFE6",
    "#B8B8B8",
    "#2E738A",
    "#8A8A8A",
    "#2EA173"
   ]
  }
 ],
 "markov": [
  {
   "id": "focus",
   "name": "水平回弧",
   "look": "状态框横向等距排列，短边在上方成弧，长回边从底部绕行，避免压住文字。",
   "file": "markov-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "四角环图",
   "look": "矩形节点贴近四角，直线箭头沿外围转向，中央留给环名。",
   "file": "markov-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "art-feedback": [
  {
   "id": "focus",
   "name": "回边分层",
   "look": "同级节点放在水平中线，局部回边各占上方独立弧区，整体回边走下方大弧。",
   "file": "art-feedback-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "矩形闭环",
   "look": "上下各一排节点，箭头沿矩形周边首尾相连，中央短词用斜体。",
   "file": "art-feedback-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "fraserlove/nntikz",
   "source": "https://github.com/fraserlove/nntikz/blob/main/assets/recurrent/lstm.png",
   "credit": "MIT · assets/recurrent/lstm.png",
   "license": "nntikz",
   "type": "GitHub",
   "id": "nnt9",
   "name": "门控回路",
   "look": "圆角大框包住内部线路，主线从左右穿过，运算符用小圆形，接口用方形，回边折角处留出符号空间。",
   "file": "nnt9.png",
   "palette": [
    "#A1A1A1",
    "#5C5C5C",
    "#CFCFCF",
    "#2E2E2E",
    "#000000"
   ]
  }
 ],
 "art-abstract": [
  {
   "id": "focus",
   "name": "三张等宽卡片",
   "look": "三张低饱和浅底卡片水平对齐，标题居上，已有小图放在下部，细箭头填在卡片间隙。",
   "file": "art-abstract-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "上升式卡片",
   "look": "等宽图文卡片逐级抬高，内部小图统一尺寸，连接箭头横向穿过相邻留白。",
   "file": "art-abstract-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/TensorFactorization/CP_factorization.png",
   "credit": "MIT · TensorFactorization/CP_factorization.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe30",
   "name": "透视张量分解",
   "look": "用半透明线框立方体和窄矩形组合，浅色面保留背面轮廓。运算符在对象中线对齐，符号注释放在外沿。",
   "file": "awe30.png",
   "palette": [
    "#FDE6CF",
    "#CFA1A1",
    "#CFCFCF",
    "#FDB8B8",
    "#A1CFA1"
   ]
  },
  {
   "label": "Nature · Harris et al. (2020) · Fig. 1",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7759461/figure/Fig1/",
   "credit": "Array programming with NumPy\n© The Author(s) 2020 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc7759461-1",
   "name": "数组图解分区",
   "look": "按主题划分白底小面板，粗体字母置顶。浅蓝网格配浅灰框，等宽标注靠近相应图元，短引线只连接邻近对象。",
   "file": "PMC7759461-1.jpg",
   "palette": [
    "#CFCFCF",
    "#A1A1A1",
    "#A1B8CF",
    "#737373",
    "#454545"
   ]
  }
 ],
 "flow": [
  {
   "id": "focus",
   "name": "横向阶段分区",
   "look": "浅灰竖栏划分阶段，首尾窄、中间宽。分支框双行平行排列，引导线在留白处汇合。",
   "file": "flow-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "纵向并行分支",
   "look": "中轴上下各一个主框，中部对称双列，左右分支色彩保持连续。",
   "file": "flow-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Nature · Harris et al. (2020) · Fig. 3",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7759461/figure/Fig3/",
   "credit": "Array programming with NumPy\n© The Author(s) 2020 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc7759461-3",
   "name": "泳道与等宽注释",
   "look": "左侧窄列放输入对象，中部浅青泳道包住竖向步骤，右侧将输出图标与等宽注释按行配齐。连接线细黑，留出一列作图文间隔。",
   "file": "PMC7759461-3.jpg",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#CFE6CF",
    "#5C5C5C",
    "#B8B8E6"
   ]
  }
 ],
 "art-flow": [
  {
   "id": "focus",
   "name": "编号泳道",
   "look": "各阶段用浅灰竖向泳道分开，阶段号置于栏顶，浅色节点框沿两条水平轨道展开。",
   "file": "art-flow-focus.png",
   "type": "美赛",
   "label": "2025-E-2508861 · Outstanding Winner · PDF p.5 · Fig. 3",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ],
   "source": "https://github.com/Catcat-Lee/Outstanding-Winner-Paper-for-Problem-E-at-ICM-2025/blob/1719086125dbad806dc06472465bfdcaa7bed957/2508861.pdf#page=5",
   "credit": "Symphony of Eco-Agriculture: A New Music of Harmonious Coexistence\n版式借鉴：浅底区域分组与分支路径的层次排布。模拟数据重绘，非原图。"
  },
  {
   "id": "plate",
   "name": "纵向合流",
   "look": "起止框居中，中间两列自上而下排列，箭头在末端对称汇合。",
   "file": "art-flow-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/Framework/tc_framework.png",
   "credit": "MIT · Framework/tc_framework.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe32",
   "name": "曲线到立体模块",
   "look": "横向阅读，左栏叠放细曲线框，中右栏用透视块体。块面低饱和，块内网格可见，标题和数学标记对准外沿。",
   "file": "awe32.png",
   "palette": [
    "#B8B8B8",
    "#CFE6CF",
    "#8AB8CF"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/Framework/LRTC-flow.png",
   "credit": "MIT · Framework/LRTC-flow.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe35",
   "name": "虚线框步骤卡",
   "look": "标题置于每个虚线边界内的上沿，左右以透视网格呼应，中央使用紧凑文本块，连接箭头避开标题。",
   "file": "awe35.png",
   "palette": [
    "#B8B8B8",
    "#CFE6CF",
    "#E6CFA1",
    "#8A8A8A"
   ]
  }
 ],
 "art-branch": [
  {
   "id": "focus",
   "name": "双轨分支",
   "look": "阶段底板分成三段，条件与结果分居左右，分支沿两行展开，路径使用不同色。",
   "file": "art-branch-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "垂直判定树",
   "look": "条件框居顶，分支并行向下，结果框成对对齐，中间留出宽白带。",
   "file": "art-branch-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  }
 ],
 "art-mechanism": [
  {
   "id": "focus",
   "name": "分区路径",
   "look": "左右窄栏承载起点与终点，宽中栏上下两条路径分别着色，边框与字色一致。",
   "file": "art-mechanism-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "分层路径",
   "look": "从上到下排布，左右两条通道以青紫区分，汇入下方强调框。",
   "file": "art-mechanism-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/matrix/linear_conv_mat.png",
   "credit": "MIT · matrix/linear_conv_mat.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe46",
   "name": "矩阵运算链",
   "look": "向量细窄、矩阵方整，浅红与浅蓝填充，单元格边缘细黑，运算符垂直居中，符号标题与各矩阵对齐。",
   "file": "awe46.png",
   "palette": [
    "#5C5C5C",
    "#8ACFE6",
    "#8A8A8A",
    "#B8E6E6",
    "#5CB8E6"
   ]
  },
  {
   "label": "xinychen/awesome-latex-drawing",
   "source": "https://github.com/xinychen/awesome-latex-drawing/blob/master/BayesNet/BCPF.png",
   "credit": "MIT · BayesNet/BCPF.png",
   "license": "awesome-latex-drawing",
   "type": "GitHub",
   "id": "awe3",
   "name": "嵌套概率图",
   "look": "空心变量圆配衬线斜体，边界框使用浅红和蓝紫描边，父子层次纵排，外围参数保留独立空白。",
   "file": "awe3.png",
   "palette": [
    "#8A8A8A",
    "#B8B8B8",
    "#8A8AE6",
    "#E6A1A1",
    "#B8B8E6"
   ]
  },
  {
   "label": "fraserlove/nntikz",
   "source": "https://github.com/fraserlove/nntikz/blob/main/assets/generative/gan.png",
   "credit": "MIT · assets/generative/gan.png",
   "license": "nntikz",
   "type": "GitHub",
   "id": "nnt21",
   "name": "梯形模块链",
   "look": "以左右收放的梯形表示主体模块，输入输出小圆与矩形沿中线水平对齐，已有支路由上方汇入，文本使用衬线体。",
   "file": "nnt21.png",
   "palette": [
    "#B8B8B8",
    "#8A8A8A",
    "#5C5C5C",
    "#171717"
   ]
  },
  {
   "label": "Nature · Harris et al. (2020) · Fig. 2",
   "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7759461/figure/Fig2/",
   "credit": "Array programming with NumPy\n© The Author(s) 2020 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/ · 原图未改动",
   "type": "期刊",
   "id": "pmc7759461-2",
   "name": "分层树状架构",
   "look": "纵向浅色分带，与左侧层名水平对齐。由下向上的青色分叉线沿中轴展开，同级文本框等高，底部灰块与上部浅蓝区分开。",
   "file": "PMC7759461-2.jpg",
   "palette": [
    "#B8E6E6",
    "#8ACFCF",
    "#8A8A8A",
    "#B8B8B8",
    "#5C5C5C"
   ]
  }
 ],
 "sankey": [
  {
   "id": "focus",
   "name": "流带内嵌标注",
   "look": "两端竖条窄而直，色带从来源端顺滑过渡，较宽带的数值沿中心排列，较窄带保持干净。",
   "file": "sankey-focus.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "id": "plate",
   "name": "并列流带图",
   "look": "左右等宽分面，分图字母与短标题同排左对齐，坐标区等高。双组流带左右展开，各组内来源分色、终点深色，半透明带之间用细白线隔开。",
   "file": "sankey-plate.png",
   "type": "工作台",
   "label": "工作台原创 · 模拟示例",
   "palette": [
    "#087F82",
    "#D95338",
    "#172F46",
    "#6759AC",
    "#DBA744"
   ]
  },
  {
   "label": "Kkkakania/matlab-scientific-figures",
   "source": "https://github.com/Kkkakania/matlab-scientific-figures/blob/main/gallery/sankey_flow.png",
   "credit": "MIT · gallery/sankey_flow.png",
   "license": "matlab-scientific-figures",
   "type": "GitHub",
   "id": "mat5",
   "name": "三列柔带",
   "look": "节点用高饱和窄竖条，同源色带透明过渡到下一列，名称贴近出口端，阶段名统一放在底边。",
   "file": "mat5.png",
   "palette": [
    "#E6CFB8",
    "#B8CFE6",
    "#8A8A8A",
    "#CF8A45",
    "#B8B8B8"
   ]
  }
 ]
};
const notices={
 "matlab-scientific-figures": "MIT License\n\nCopyright (c) 2026 MATLAB Scientific Figures contributors\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n",
 "BeautifulFigures": "MIT License\n\nCopyright (c) 2025 Andrey Churkin\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n",
 "ggrain": "MIT License\nCopyright (c) 2022 Nicholas Judd\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n",
 "Raincloud-plot-modern": "MIT License\n\nCopyright (c) 2025 Yuki Sakai\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n",
 "awesome-latex-drawing": "MIT License\n\nCopyright (c) 2019 Xinyu Chen\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n",
 "nntikz": "MIT License\n\nCopyright (c) 2024 Fraser Love\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the \"Software\"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n"
};
function items(){
 const rows=extra.map(([id,name,cat,use,fields,draw,check,ref])=>({id,name,cat,use,fields,draw,check,ref,styles:themes,dir:'figures/atlas'}));
 for(const [id,cat,use,check,ref] of classic){
  const c=D.figures.charts.find(x=>x.id===id);
  rows.push({id,cat,use,check,ref,name:c.name,fields:c.fields.map(f=>f.label).join('、'),draw:c.prompt,styles:D.figures.styles,dir:'figures/gallery'});
 }
 for(const [key,use,fields,draw,check,ref] of art){
  const c=D.artwork.kinds.find(x=>x.id===key);
  rows.push({id:'art-'+key,name:c.name,cat:'机制流程',use,fields,draw,check,ref,styles:D.artwork.styles,dir:'artwork/previews'});
 }
 const order='convergence coverage fan radar network contour gantt violin markov shap art-flow pareto'.split(' ');
 for(const c of rows){c.colors=c.styles;c.styles=[...layouts[c.id],...c.colors]}
 return rows.sort((a,b)=>(order.indexOf(a.id)+1||99)-(order.indexOf(b.id)+1||99));
}
const src=(c,s)=>s.file?url('figures/atlas/'+s.file):url(c.dir+'/'+(c.colors===themes?c.id+'-'+s.id:s.id+'/'+c.id.replace(/^art-/,''))+'.png');
const ink=s=>s.palette||s.colors;
const gh=r=>'https://github.com/'+r[1];
const guides=Object.fromEntries(split(`
convergence|同一个指标随迭代步、时间或计算预算变化的记录。单次运行也可以画，多次重复才适合展示波动范围。|线条纤细连贯，主线比辅助线略粗。已有区间带用主线同色、约 15% 不透明度，边缘不描线。
gantt|每项任务有起止时间，或有开始时间和时长。适合查看并行、先后与空档。|水平条高约占行距六成，行间留白，条内文字居中。已有时点标记用细虚线。
parallel|一行一个对象，多列可比的数值指标，想同时查看多个对象的指标组合。|竖轴等距，背景折线细而淡，重点折线保持实色，转折位置用小圆点。
radar|少量对象在同一组指标上的可比评分，各指标方向和量程已经统一。|极轴网格轻淡，外圈文字留足边距，轮廓清晰，重叠填色不透明度约 12%。
waterfall|已知起点、终点，以及能相加的各项正负变化。|柱宽约占间距七成，增减色对比明确，连接线细短，柱内标注保持高对比。
bump|同一批对象在多轮或多个时期的名次，关注相对位置的变化。|各条轨迹保持颜色连续，节点圆润，末端标签右移留白，交叉密集处降低线宽。
stack|每个时点有多个互不重叠且能相加的分量，想一起看总量和构成。|相邻色块拉开明度，边缘贴合无重描，图例横向紧凑排列。
violin|每个组都有多条原始数值，想看分布形状。只有均值时无法判断密度。|镜像轮廓用低饱和填充，散点小而半透明，中心标记用深色实心符号。
ridge|多组同单位的数值样本，组别有自然顺序，适合比较峰形和位置。|曲线层叠处用底色细边分隔，明度逐层过渡，左侧标签对齐各自基线。
calendar|带日期和小时的观测记录，想对照周内不同时间段。|网格紧密排列，间隙极窄；刻度短而稀疏，色条高度与网格对齐。
correlation|每个样本同时测量多个数值变量，或已有相关系数矩阵。|方格保持正方形，发散色阶中段接近背景色，格内数字随底色切换深浅。
tree|对象间的距离或已计算好的层次合并关系，适合展示由小组到大组的层级。|分支转角利落，线宽一致，靠近叶端的标签等距排开，颜色沿分支延续。
clusters|每个样本有平面位置或二维投影及所属类别，想查看类间分离与重叠。|小点以半透明色叠加，不同组兼用形状区分，已有中心标记用高对比描边。
bubble|每个对象有两个位置指标和一个非负规模值，适合在散点位置上同时比较规模。|气泡加极细轮廓，填色轻透，重叠处保留边界。图例与主图保持相同描边。
contour|两个连续自变量与一个响应值，采样覆盖了二维区域，适合查看等值区域。|相邻色阶平顺过渡，等值边界用低对比细线，强调标记与底色形成强对比。
surface|两个连续自变量和对应的响应高度，已有规则网格或可靠的拟合曲面。|采用克制的斜俯视角，曲面网线细而浅，弱化背板，轴标签与曲面互不遮挡。
stream|平面上各位置有方向和大小，通常用两个速度分量表示。|流线圆滑，箭头小而清晰，疏密均衡，实体边界轮廓独立清楚。
voronoi|已知多个站点的位置，按直线距离划分最近服务范围。若按实际通行时间分区，需另有路网信息。|区域以浅色块铺开，邻接边界用窄底色线分隔，点位用高对比实心标记。
coverage|有设施位置、需求点和服务半径或可达范围。只知道各区总量时，无法判断具体哪些点被覆盖。|范围面用低透明度填色，使交叠处仍能辨认。中心符号与普通点以大小、形状和明度区分，保持空间比例。
network|有节点及节点之间的连接记录，可附方向、权重或社群编号。|节点加底色细描边，连线细而透明置于下层，不同连线类型辅以虚实区分。
neural|有网络各层、层间连接和维度说明，适合解释结构与信息流。|同层节点等距，层间留出均衡空隙。节点实色，连接线纤细，箭头轻巧。
roc|二分类真实标签和连续预测分数，想比较不同阈值下的误报率和命中率。|主曲线清晰，加轻薄同色填充时保持网格可见；已有参考线用对比色虚线。
pr|二分类真实标签和连续分数，尤其适合正样本少、需要权衡查准率与召回率的情况。|曲线拐点清晰，辅助水平线低饱和且使用虚线，图例放在曲线外的留白处。
confusion|同一批样本逐一对应的真实类别和预测类别，或已汇总的交叉计数表。|矩阵方格紧贴，格内数字居中，深色格配浅字，行列标题保持水平易读。
rolling|每轮训练、验证或测试的起止位置，适合查看窗口如何随时间推进。|时间块水平对齐，不同阶段用稳定色块区分，空档保持底色，各行等高。
learning|不同训练样本量下的训练与验证得分，适合查看样本增加时的表现。|成对曲线用明度相近的对比色，已有波动带使用浅色透明填充，带边无重线。
shap|每个样本每个特征的 SHAP 值及对应特征值。单个全局重要性分数不足以画出点群。|点群使用细小、略透明的圆点，中心参考线细而中性，连续色条窄且与图同高。
acf|按固定间隔排列的序列或残差，适合查看不同滞后期的关联。|竖线纤细，端点为实心小圆，基线清晰，已有区间用浅色横带铺底。
fan|每个未来时点有多条模拟路径或多组预测分位数。只有单条点预测时不适用。|同色带从外向内逐层加深，层间不描边，中央曲线用高对比实线。
ternary|每条记录由三个非负分量组成，三者之和固定，适合比较不同配比。|三角形边长等比，内部网格极浅，顶点标签外移，散点以底色细边分开。
rose|一组方向角及其频次或权重，适合查看方向集中程度。|扇区之间留细缝，同心圆线淡化，方位字样等距外排，中心留白干净。
markov|离散状态和相邻时刻的转移记录，或已有状态转移矩阵。|节点内部标签居中，双向弧线分开，箭头止于节点边缘，边上文字加底色衬垫。
line|有顺序的时间或数值坐标，以及对应的连续观测值。多组可共用同一横轴。|主线清晰，辅助线稍细，点标记疏朗，已有缺口保留断开效果。
band|每个横坐标对应一个中心值及一对上下界，适合展示估计范围。|中线实色，带状区域同色半透明，无厚边框，图例色块和图内透明度一致。
scatter|每个样本有一对数值，可附类别，想直接观察两者关系。|点径统一且适中，密集区域降低不透明度，分组兼用点形与色彩。
bar|每个类别有一个可比数值，适合比较大小或排序。|柱身干净平直，间距约为柱宽一半，类别标签右对齐，数值标注与柱端保持等距。
interval|每组有一个估计值和对应上下界，适合比较估计精度。|中心点醒目，误差线纤细，端帽短而一致，参考线使用浅灰虚线。
paired|每个对象在两种条件下各有一个同单位的值，可以一一配对。|两端点颜色或形状不同，连接线用中性浅色，标签与点列留出固定间距。
box|多组原始观测，或已知各组四分位数与须端值，适合比较中位数和离散程度。|箱体浅填色配细轮廓，中位线加深，须线轻细，已有观测点采用半透明小点。
ecdf|一组或多组原始数值，想查看低于某个阈值的样本比例。|阶梯转折保持直角，组间使用不同线型，辅助网格比轨迹浅。
hist|一列数值型观测，想查看不同区间中样本的集中程度。|相邻柱紧靠，使用底色细边，主色统一，网格淡化并置于柱后。
heatmap|两组分类或坐标构成行列，每格对应一个可比较的数值。|色块整齐，色阶明度连续，缺失标记与低值色明显不同，色条紧靠图边。
hexbin|大量成对数值，普通散点严重遮挡，主要关心局部密度。|六边形边缘紧密无缝，色阶由浅至深，弱化外框与网格。
parity|同一批对象的真实值与预测值逐一匹配，且单位相同。|坐标区等比，散点轻透，对角参考线用细虚线并与点色区分。
residual|逐条预测值与真实值或已计算的残差，适合观察误差是否随预测水平变化。|散点小而轻透，零线醒目但不压过点群，其他网格尽量淡。
calibration|每条记录有预测概率与实际二元结果，适合检查概率和实际发生频率是否一致。|折线与点标清楚，对角参考线用低饱和虚线，坐标区保持等比。
pareto|同一批候选方案各有两个目标值，并且知道每个目标是越大越好还是越小越好。|背景点浅淡，已有前沿点使用实色和细描边，重点标注用短引线。
tornado|各参数分别变化时，结果相对同一基准的变化量，通常每个参数有两端结果。|中央基准线细而清晰，左右色块或端点使用对比色，参数名称整齐对齐。
route|有空间坐标和访问次序，可按车辆或路线分组。只有点位时无法确定行进顺序。|路径线连贯，各路线色彩稳定，起终点符号互异，标签避开转折和交叉处。
flow|有步骤清单和明确的先后依赖，适合表现分支、并行与汇合。|框体沿网格对齐，同级等距，转角统一，箭头与框边保留细小间隙。
sankey|每条记录说明从哪里流向哪里，以及同口径的非负流量。|流带平滑半透明，节点边缘清晰，文字置于色带外侧，避免遮蔽窄带。
art-flow|已知阶段、先后顺序和各阶段产物，文字材料即可，不要求数值表。|阶段卡片沿主轴对齐，标题字重一致，说明文字稍小，箭头间距均衡。
art-mechanism|已知因素之间的作用关系、方向或正负影响，适合梳理机制假设。|节点按层次疏朗排布，汇入线错开，关系标记贴近线段且与背景有反差。
art-branch|有明确的判断条件、不同分支及各自结果，适合说明分类或决策规则。|判断框与普通框轮廓有别，分支标签靠近出边，左右留白均衡。
art-feedback|存在能回到起点的影响链，适合表达增强、抑制或延迟反馈。|回边沿外围绕行，箭头与极性标记避开节点，环内保留充足空白。
art-abstract|掌握研究对象、主要方法和结果，想用一幅图概览全文。|分区边界轻淡，图标笔画一致，标题与说明形成两级字重，区块间用留白分隔。
`).map(([id,data,look])=>[id,{data,look}]));
const filename=s=>s.file?.endsWith('.jpg')?'reference.jpg':'reference.png';
const sourceNote=s=>[s.label,s.source,s.credit,notices[s.license]].filter(Boolean).join('\n');
const diagramSkill=(c,s)=>`---
name: mcm-${c.id}-${s.id}-style
description: 使用「${s.name}」的构图、图形笔触与排版，仅限定外观。
---

# ${s.name}

以随附 ${filename(s)} 为视觉参考，沿用用户另行指定的内容、图型、文字与数据映射。示例中的标题、变量、数值、分组和结论均不带入。已有元素按下列方式排版，不为复刻版式添加统计量、数据或多余面板。

## 构图与绘制
${s.look}

## 视觉层级
${s.type==='GitHub'||s.type==='期刊'?'比照参考图中主绘图区和辅助区的面积比例，沿用原图的字形、图例位置和线条轻重。以下为参考图提取的近似色，优先遵循原图中的配色角色。':s.id==='plate'?'白底，左上衬线粗标题，下方一道浅灰细分隔线。正文用深蓝无衬线，分区标题小号加粗。':'白底，左上无衬线粗标题，标题与绘图区之间用极细浅灰横线分隔。主体占画布约四分之三高度，细节标记用高对比色。'}
参考色板　${ink(s).join(' / ')}。只使用匹配图中元素的颜色。保持网格与辅助线弱于主线，文字不压线，缩放后不截断。无对应元素的规则直接略过。
`;
const skill=(c,s)=>{
 if(s.file)return diagramSkill(c,s);
 const colors=ink(s),art=!!s.colors,custom=c.colors===themes;
 const bg=s.bg||(custom?colors[0]:'#FFFFFF'),fg=s.ink||(custom?colors[1]:colors[3]);
 const accents=custom?colors.slice(2):art?colors.slice(0,3):colors;
 return `---
name: mcm-${c.id}-${s.id}-style
description: 仅将参考图的视觉风格应用到用户另行指定的绘图任务。
---

# ${s.name} · 外观规范

仅参考 reference.png 的外观。保留用户指定的图型、内容、文字和数据映射，不沿用样图的题目、数值或标签。

## 配色
背景 ${bg}，文字 ${fg}，主色 ${accents[0]}，辅助色依次为 ${accents.slice(1).join('、')}。按需取色，无须用满。${s.id==='mono'?'采用灰度层次、虚实线和点形区分元素。':s.id==='accessible'?'用点形、线型或纹理辅助辨色。':'强调色仅用于视觉重点，弱化次要元素。'}

## 图形细节
只对成图中已有的元素应用以下样式，无对应元素时略过。
${guides[c.id].look}

## 排版
${s.id==='policy'?'标题用衬线体，正文用清晰的无衬线体。':'使用清晰的无衬线体，标题半粗，正文常规字重。'}按最终显示尺寸，标题约为标注字号的 1.3 倍。四周留白约为短边的 6%，为长标签适当扩展。线条以 1.5 pt 为基准，辅助线约 0.6 pt。图例避开主体，移除厚边框、投影及多余装饰。缩放后保持文字清晰、比例自然、标注互不遮挡。
`;
};
let source='',group='',query='',selected,style,scroll=0;
const currentSkill=()=>skill(selected,style);
const palette=s=>'<span class="at-ink">'+ink(s).slice(0,5).map(x=>`<i style="background:${esc(x)}"></i>`).join('')+'</span>';
const resource=r=>`<a class="at-repo" href="${gh(r)}" target="_blank" rel="noopener noreferrer"><small>${r[0]} · ${r[3]||'许可请查原仓库'}</small><strong>${r[1]} ↗</strong><span>${r[2]}</span></a>`;
const variants=c=>[...layouts[c.id],c.colors[0]];
const family=s=>s.type||'基础版式';
const chips=(srcs,active,actName)=>srcs.map(([v,n])=>btn(n,actName,v,'pill '+(v===active?'active':''))).join('');
function list(){
 const all=items(),n=all.reduce((a,c)=>a+c.styles.length,0),count=all.reduce((a,c)=>a+variants(c).length,0);
 const filters=[['','按图型'],['全部','全部画法'],['期刊','期刊原图'],['美赛','美赛论文重绘'],['GitHub','GitHub 原图']];
 return heading('科研生图',`${all.length} 种图型 · ${count} 个构图示例 · 含配色共 ${n} 张图。每张图配有独立的外观 Skill。`,(typeof location!=='undefined'&&['127.0.0.1','localhost','[::1]'].includes(location.hostname)&&D.installs?.['library/output/figure-study/index.json']!==false?go('figures/winners','美赛获奖论文插图 →','primary'):'')+go('figures/resources','GitHub 工具索引 ↗','btn'))+
 `<section class="at-tools"><div class="chips at-sources">${chips(filters,source,'atSource')}</div><input type="search" id="at-search" aria-label="搜索图型、画法或出处" placeholder="搜索画法、数据或来源，例如 边缘、覆盖、Nature、2025" value="${esc(query)}"><div class="chips at-groups">${chips(['',...new Set(all.map(c=>c.cat))].map(t=>[t,t||'全部题型']),group,'atGroup')}</div></section><div id="at-list"></div>`;
}
function cards(){
 const words=query.trim().toLowerCase().split(/\s+/),rows=[];
 for(const c of items()){
  if(group&&c.cat!==group)continue;
  const choices=source?variants(c):[...layouts[c.id].filter(s=>s.source),...layouts[c.id].filter(s=>!s.source),...c.colors];
  for(const s of choices){
   if(source&&source!=='全部'&&family(s)!==source)continue;
   const text=[c.id,c.cat,c.name,guides[c.id].data,c.use,c.fields,s.name,s.look,s.label,s.credit,s.type].join(' ').toLowerCase();
   if(!words.every(w=>text.includes(w)))continue;
   rows.push([c,s]);if(!source)break;
  }
 }
 $('#at-list').innerHTML=`<div class="at-count"><strong>${group||'全部题型'} · ${rows.length} ${source?'张样图':'种图型'}</strong><small>点击查看大图、来源与外观 Skill</small></div><div class="at-grid">${rows.map(([c,s])=>`<a class="at-tile" href="#figures/${c.id}~${s.id}"><div class="at-thumb"><img loading="lazy" src="${src(c,s)}" alt="${c.name} · ${s.name}"></div><div class="at-meta"><small>${source?family(s):c.cat}　/　${source?c.name:variants(c).length+' 种画法'}</small>${palette(s)}</div><h3>${source?s.name:c.name} <span>↗</span></h3><p>${source?esc(s.label||s.name):guides[c.id].data}</p></a>`).join('')}</div>`+(rows.length?'':'<div class="empty">没有匹配的样图。 '+btn('清空筛选','atReset')+'</div>');
}
function choice(c,s){
 return `<button type="button" data-act="atStyle" data-value="${s.id}"><img src="${src(c,s)}" alt="">${s.file?s.name:'基础版式'}<small>${family(s)}</small></button>`;
}
function page(arg){
 selected=null;
 if(arg==='resources')return heading('GitHub 绘图资源','按用途整理的外部项目。样图详情标注原图或重绘来源，使用外部代码、图片或子目录时请核对原许可。',go('figures','返回图库','btn'))+
 [...new Set(repos.map(r=>r[0]))].map(k=>`<h2 class="at-section">${k}</h2><div class="at-grid">${repos.filter(r=>r[0]===k).map(resource).join('')}</div>`).join('');
 const [id,sid]=arg.split('~'),c=items().find(x=>x.id===(id==='art'?'art-flow':id));
 if(!c)return list();
 selected=c;style=c.styles.find(s=>s.id===sid)||c.styles.find(s=>s.source)||c.styles[0];
 return `<div class="at-nav">${go('figures','← 返回图库')}<span>${c.cat}　/　${variants(c).length} 种画法</span></div>
 <div class="at-detail"><div><div id="at-picture"></div><h3 class="at-section">选择画法</h3>
 <div class="at-choices">${variants(c).map(s=>choice(c,s)).join('')}</div>
 <details class="at-colors"><summary>基础版式的配色 · ${c.colors.length} 套</summary><div class="at-choices">${c.colors.map(s=>`<button data-act="atStyle" data-value="${s.id}"><img src="${src(c,s)}" alt="">${s.name}</button>`).join('')}</div></details>
 <h3 class="at-section">相关 GitHub 项目</h3>${resource(repos[c.ref])}</div>
 <div class="at-panel"><small>${c.cat}　 /　 AGENT SKILL</small><h1>${c.name}</h1>
 <h4>什么数据适合这类图？</h4><p>${guides[c.id].data}</p>
 <h4>应用举例</h4><p>${c.use}</p>
 <div class="at-count"><strong>外观 Skill</strong><span id="atKit"></span>${btn('复制外观 Skill','atCopy','','primary')}</div>
 <small>只控制绘图外观。上面的选图说明不会写入 Skill，具体需求请另发给 Agent。</small>
 <textarea readonly aria-label="完整外观 Skill" id="at-text"></textarea>
 <div class="buttons">${btn('打包下载图片 + Skill','atPack','','primary')}${btn('下载 SKILL.md','atMd')}</div>
 <small>压缩包内含参考图和 SKILL.md。外部样图另附来源说明。</small></div></div>`;
}
function refresh(){
 const c=selected,s=style,image=src(c,s);
 $('#at-picture').innerHTML=`<a class="at-full" href="${image}" target="_blank" rel="noopener"><img src="${image}" alt="${c.name} · ${s.name}"></a><div class="at-count"><strong>${s.name}　${palette(s)}</strong><a class="btn mini" href="${image}" download="${filename(s)}">下载参考图 ↓</a></div>
 <div class="at-note">${esc(s.look||guides[c.id].look)}</div><div class="at-credit">${s.source?`<a target="_blank" rel="noopener noreferrer" href="${esc(s.source)}">${esc(s.label)} ↗</a><small>${esc(s.credit)}</small>${s.license?`<details><summary>查看许可</summary><pre>${esc(notices[s.license])}</pre></details>`:''}`:esc(s.label||'工作台基础版式 · '+s.name)}</div>`;
 $('#atKit').innerHTML=taskKit.addButton('fig:'+c.id+'~'+s.id);$('#at-text').value=currentSkill();$('#at-text').scrollTop=0;
 $$('.at-choices button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.value===s.id||(!s.file&&!b.closest('.at-colors')&&b.dataset.value===c.colors[0].id)));
}
function bind(){
 if(selected){
  refresh();return;
 }
 const el=$('#at-search');if(!el)return;
 el.oninput=()=>{scroll=0;query=el.value;cards()};cards();
 $('#at-list').addEventListener('click',()=>{scroll=window.scrollY},true);
 if(scroll)window.scrollTo(0,scroll);
}
act.atSource=(v,b)=>{source=v;scroll=0;$$('.at-sources button').forEach(x=>x.classList.toggle('active',b===x));cards()};
act.atGroup=(g,b)=>{group=g;scroll=0;$$('.at-groups button').forEach(x=>x.classList.toggle('active',b===x));cards()};
act.atReset=()=>{query=group=source='';scroll=0;$('#at-search').value='';$('.at-sources button').click();$('.at-groups button').click()};
act.atStyle=id=>{style=selected.styles.find(s=>s.id===id);history.replaceState(null,'','#figures/'+selected.id+'~'+id);refresh()};
act.atCopy=()=>copy(currentSkill());
function download(blob,name){
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
}
act.atMd=()=>download(new Blob([currentSkill()],{type:'text/markdown;charset=utf-8'}),'SKILL.md');
// ZIP stored entries: PNG is already compressed. Keep all data inside the browser.
function pack(files){
 const enc=new TextEncoder(),body=[],directory=[];
 const le=(x,n=4)=>Uint8Array.from({length:n},(_,i)=>x>>>(8*i)&255);
 let offset=0;
 for(const [name,data] of files){
  let crc=-1;
  for(const byte of data){crc^=byte;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
  const path=enc.encode(name);
  const common=[20,0,0,8,0,0,0,0,33,0,...le(~crc),...le(data.length),...le(data.length),...le(path.length,2),0,0];
  const h=new Uint8Array([80,75,3,4,...common,...path]);body.push(h,data);
  directory.push(80,75,1,2,20,0,...common,...Array(10).fill(0),...le(offset),...path);
  offset+=h.length+data.length;
 }
 return new Blob([...body,new Uint8Array(directory),new Uint8Array([80,75,5,6,0,0,0,0,...le(files.length,2),...le(files.length,2),...le(directory.length),...le(offset),0,0])],{type:'application/zip'});
}
act.atPack=async()=>{
 const c=selected,s=style,content=currentSkill(),res=await fetch(src(c,s));
 if(!res.ok||!res.headers.get('content-type')?.includes(filename(s).endsWith('jpg')?'image/jpeg':'image/png'))throw Error('参考图读取失败，请重新加载样图。');
 const entries=[['SKILL.md',new TextEncoder().encode(content)],[filename(s),new Uint8Array(await res.arrayBuffer())]];
 if(s.source)entries.push(['SOURCE.txt',new TextEncoder().encode(sourceNote(s))]);
 download(pack(entries),'mcm-'+c.id+'-'+s.id+'.zip');
};
return {page,bind,items,pack,download,repos,src,skill,filename,sourceNote};
})();