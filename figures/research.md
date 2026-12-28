# 科研绘图参考书架

筛选标准为能看到原始规范、示例图、代码或完整技能说明。每项都给出在美赛里可以直接尝试的练习。优先级从竞赛规则、证据表达，到实现工具，最后是 AI 与扩展资源。核对日期为 2026 年 12 月 28 日（北京时间）。外链内容和工具依赖可能更新。这里没有自动安装、执行第三方脚本或把输入传给外部模型。

## 先查比赛与图的证据

| 资源 | 对应做法 |
| --- | --- |
| [COMAP 竞赛说明](https://contest.comap.com/undergraduate/contests/mcm/instructions.php) | 搜索 “Preparing” 与 “Use of AI”。检查可读字号、整份 PDF、图表出处、页数和匿名性。外部图表在出现处标示具体来源。 |
| [COMAP AI 使用政策及示例](https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf) | 图、代码、翻译或文字涉及 AI 时保留真实工具、版本、用途、输入输出及核验记录，按当年说明完成文内引用、参考文献和另附报告。 |
| [COMAP 历年题目与结果索引](https://contest.comap.com/undergraduate/contests/matrix/index.html) | 先读任务动词、量化约束和受众，再打开 [18 题选图对照](cases.md)。部分旧题链接是会员资源页。 |
| [Rougier 等，Ten Simple Rules for Better Figures](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1003833) | 把每幅图拟成一个问题，再检查轴范围和构图是否夸大答案。练习缩小到版心宽度后重读。 |
| [Nature 科研图规格](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) | 学习标单位、矢量输出、嵌入字体和可编辑文字的做法。字号与版式以 COMAP 当届说明为准。 |
| [Nature 科学插图编辑案例](https://www.nature.com/documents/Nature_scientific_illustration_author_guide.pdf) | 对照其箭头和层次示例，在机制图中每种线型只表达一种关系。 |
| [ONS 可视化原则](https://service-manual.ons.gov.uk/data-visualisation/guidance/principles) | 面向市长、公众、教练的备忘录优先选能支持行动的对比，用图外文字解释影响。 |
| [英国政府分析部门，图表发布](https://analysisfunction.civilservice.gov.uk/support/communicating-analysis/introduction-to-data-visualisation-e-learning/module-10-publishing-charts/) | 用一段等价文字描述趋势与适用范围。分开标题、统计口径与图下解释，避免重复堆叠。 |

## 选图、颜色和不确定性

| 资源 | 推荐练习 |
| --- | --- |
| [Financial Times · Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary) | 先区分变化、排序、分布、流动和偏离，再挑选针对问题的图型。可与本地分类对照。 |
| [Data to Viz](https://www.data-to-viz.com/) | 从变量类型和数量反推候选图型，再看对应的常见误区。 |
| [Claus Wilke，Visualizing uncertainty](https://clauswilke.com/dataviz/visualizing-uncertainty.html) | 对同一问题尝试点区间、分布和预测带，比较不同读者容易误读的部分。 |
| [Claus Wilke，图题与图注](https://clauswilke.com/dataviz/figure-titles-captions.html) | 把主要比较、抽样范围和区间含义写进完整图注。 |
| [Seaborn，Statistical estimation and error bars](https://seaborn.pydata.org/tutorial/error_bars.html) | 先判断要表示观测分散还是估计误差，再决定传入 low 和 high 的口径。 |
| [Crameri 等，The misuse of colour in science communication](https://www.nature.com/articles/s41467-020-19160-7) | 把彩虹色梯度换成有序明度，检查是否仍然看得见原有边界。 |
| [Okabe 与 Ito，Color Universal Design](https://jfly.uni-koeln.de/color/) | 一类数据保留颜色、线型或点形中的至少两种可辨线索。本地配色参考了此思路，未作全面色觉认证。 |
| [Matplotlib 色图选择指南](https://matplotlib.org/stable/users/explain/colors/colormaps.html) | 正数浓度、频数用顺序色图。带方向的差值围绕有意义的零值居中。 |
| [Datawrapper 辨色实例](https://www.datawrapper.de/blog/colorblindness-part2) | 在不同模拟条件下重新审查标签、对比度和图例位置。 |

## 论文级代码与例图

| 资源 | 用途与边界 |
| --- | --- |
| [Matplotlib 图库](https://matplotlib.org/stable/gallery/index.html) · [官方速查表](https://github.com/matplotlib/cheatsheets) | 需要定制面板、图例、共享坐标轴和注释时从相应最小例子出发。 |
| [Scientific Visualization — Python & Matplotlib](https://github.com/rougier/scientific-visualization-book) | 研习画布尺寸、图层、文字摆放和科学出版示例。选一幅版式，换成自己的数据重新构建。 |
| [SciencePlots](https://github.com/garrettj403/SciencePlots) | 学习组织可切换的 Matplotlib 风格。部分样式依赖 LaTeX 和额外字体，本地模板不需要它。 |
| [Python Graph Gallery](https://python-graph-gallery.com/) | 搜索分面、山脊、密度和地图的具体案例。避免只复制代码而忽略输入假设。 |
| [NIST 回归模型诊断](https://www.itl.nist.gov/div898/handbook/pmd/section4/pmd44.htm) | 将拟合指标与残差图结合，检查变量遗漏和误差结构。 |
| [scikit-learn 概率校准](https://scikit-learn.org/stable/modules/calibration.html) | 理解观测频率、分箱和预测概率分布。用独立数据检查可靠性。 |
| [pymoo 双目标约束示例](https://pymoo.org/getting_started/part_1.html) | 统一最小化方向并在比较非支配方案前验证可行性。 |
| [GeoPandas 仓库](https://github.com/geopandas/geopandas) · [投影指南](https://geopandas.org/en/stable/docs/user_guide/projections.html) | 路网场景先确认 CRS 与投影，再计算距离。单纯的等比例横纵轴无法修正经纬度。 |
| [Datashader](https://github.com/holoviz/datashader) | 百万点以上探索时研究栅格聚合。图注声明用计数、均值还是其他聚合量。 |
| [Vega-Lite](https://github.com/vega/vega-lite) | 小组探索阶段适合联动筛选。最终 PDF 要能在无悬停、无交互的情况下表达相同结论。 |

## 流程图与 AI 技能

| 资源 | 值得借鉴的部分 | 使用前留意 |
| --- | --- | --- |
| [Mermaid 仓库](https://github.com/mermaid-js/mermaid) · [流程图语法](https://mermaid.js.org/syntax/flowchart.html) | 判断条件、分支、分组、反馈边可用文本维护 | 核对不同渲染器版本，导出后复核箭头和断行。 |
| [Graphviz dot](https://graphviz.org/docs/layouts/dot/) | 大型有向图可按依赖分层，对齐节点与层级 | 交叉较多时拆图，不让布局暗示不存在的因果。 |
| [draw.io Desktop](https://github.com/jgraph/drawio-desktop) | 离线手工修正泳道和节点位置，便于保留可编辑源文件 | 最后从源文件直接导出矢量版本，检查字体。 |
| [K-Dense · scientific-visualization](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-visualization/SKILL.md) | 先定义证据目标，再审查误差、缺失、色彩和输出格式 | 期刊要求与美赛要求分开处理。 |
| [K-Dense · scientific-schematics](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-schematics/SKILL.md) | 将示意草图和评审反馈分轮处理 | 上游实现涉及外部服务与密钥。仅借鉴组织方式，数量与方向依旧回到源材料。 |
| [PaperBanana · SKILL.md](https://github.com/dwzhu-pku/PaperBanana/blob/main/skill/SKILL.md) | 从正文提炼视觉任务，先规划、再出稿、再审查 | 上游依赖外部模型。复现赛题图时，优先在本地依据原始数据和公式绘制。 |

本工具包自己的 [SKILL.md](mcm-figures/SKILL.md) 与 [提示词练习](mcm-figures/references/prompts.md) 可直接供 Codex 读取。实际图样由本地 Python 程序生成，没有复制以上仓库的图或执行其在线模型接口。
