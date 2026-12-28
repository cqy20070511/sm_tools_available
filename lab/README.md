# 实验数据复核与论文结果整理

把一次实验、一次回测或若干组测量放到同一张表，每行对应一个观测单位。这个工具会复核数据质量，比较已生成的预测结果，并输出可追溯到原表行号的 CSV、中英文报告和本地 AI 摘要。运行过程无需联网。

**先看一份完整样例**　[月水位输入](example/lake_ontario.csv) · [中文报告](example/results/report.md) · [英文初稿](example/results/results_en.md) · [切片指标](example/results/metrics.csv) · [逐行残差](example/results/residuals.csv) · [AI 事实包](example/results/prompt.txt)

## 1　怎样准备输入

| 目的 | 建议选项 | 首先核对 |
| --- | --- | --- |
| 整理原始实测或仿真数据 | 可直接读整表，或选目标列 target | 缺失符号、量纲、编号、异常值和重复原因 |
| 比较处理组、情景或算法 | group 填组名列，target 填观测值或运行结果 | 每个组究竟有多少个独立对象。重复测量不等于独立重复 |
| 比较回归或预测误差 | actual、predicted，可选 baseline | 三列要在同一行对齐同一对象、时点和预测步长，单位一致 |
| 检查外推 | 另选 time_col，表中保留 split 列 | 报告 test 的单独结果。总体指标可能含训练记录 |
| 检查多条时间序列 | group 填序列或对象 ID，time_col 填时间列 | 在每个对象内检查时间顺序。若改用季节分组，顺序检查也按季节进行 |

例如售后需求的三条记录可按下表整理。这里的数字仅示范表形。

| date | site | actual | predicted | baseline | split |
| --- | --- | ---: | ---: | ---: | --- |
| 2026-01-01 | S1 | 0 | 1.2 | 2 | train |
| 2026-01-02 | S1 | 3 | 2.2 | 0 | test |
| 2026-01-03 | S1 | 4 | 3.1 | 3 | test |

选 actual、predicted、baseline 时使用不同列，工具不会替你按日期跨文件连接。输入还没有预测结果时，先做摘要，建模后再导入包含同批预测值的表。仅选 target 和 predicted 时会用目标列作为实测值。unit 只是单位标注，不能代替换算。给分类、概率预测或生存数据选指标时，还需要对应的专业评价方法。

## 2　在项目根目录运行

项目的依赖表已含 pandas、NumPy、SciPy 和 openpyxl。以下命令使用随项目安装的 Python 环境。

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m lab lab/example/lake_ontario.csv --inspect
.\.venv\Scripts\python.exe -X utf8 -m lab lab/example/lake_ontario.csv --out output/lab --group season --target actual --actual actual --predicted predicted --baseline baseline --time-col date --unit m
~~~

查看 Excel 工作簿的工作表、表头和编码信息，再分析其中一张表。以下命令需要已缓存的 2024 D 附件。

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m lab corpus/raw/2024_Problem_D_Great_Lakes.xlsx --sheet "Lake Ontario" --inspect
.\.venv\Scripts\python.exe -X utf8 -m lab corpus/raw/2024_Problem_D_Great_Lakes.xlsx --sheet "Lake Ontario" --target Jan --time-col Year --unit m --out output/lab_january
~~~

在 Python 中直接调用也可以。传入 None 作为输出目录时只返回内存结果。重复指定含同名输出的文件夹会新建带时间戳的子目录。

~~~python
from lab import analyze, inspect_table

source = "lab/example/lake_ontario.csv"
print(inspect_table(source)["columns"])
result = analyze(source, "output/lab", group="season", target="actual",
                 actual="actual", predicted="predicted", baseline="baseline",
                 time_col="date", unit="m")
print(result["evaluation"]["model"])
print(result["files"])
~~~

返回字典可直接作 JSON 序列化。程序调用得到绝对文件路径，保存的 results.json 使用同目录相对文件名，方便打包转移。选项不适用时不会输出相应的明细表。

| 文件 | 用途 |
| --- | --- |
| report.md、results_en.md | 先审阅中文版的统计口径和风险，再补写英文研究对象、方法和限制 |
| profile.csv、flags.csv | 各列完整统计、无效数值或异常值定位。每列每类各保留最多 5,000 条定位，计数覆盖全部 |
| tidy.csv | 每行附原表起始行号 source_row 和重复标记 duplicate。若同名字段已存在，新增字段前加下划线 |
| groups.csv | 各组有效样本量、不可用量、分位数、标准差和均值区间 |
| residuals.csv | residual 为实测减预测，正值表示低估。paired 表示是否纳入整体配对，unavailable 记录缺失角色 |
| metrics.csv | 把 scope 筛为 overall、group、time 或 split，可分别读整体、分组、时间窗口和划分标签 |
| time_diagnostics.csv | 每个组的逆序次数、重复时点数、时间起止与有效记录数 |
| results.json | 源文件名、SHA-256、工作表、列映射、统计摘要、警告和报告。无需保留本机路径 |
| prompt.txt | 最多 2,900 个字符的本地 AI 事实包。保留关键字段、指标和部分切片，长标签可能截断 |

## 3　真题数据演练

使用 [2024 ICM D 题资料页](https://www.comap.org/membership/member-resources/item/great-lakes-water-problem) 对应附件 Problem_D_Great_Lakes.xlsx 的 Lake Ontario 工作表。第 7 行起是年与月份，单位为米。工作表注明该序列来自协调测站网络的全湖月均水位，引用 [美国陆军工程兵团五大湖水位资料](https://www.lre.usace.army.mil/Missions/Great-Lakes-Information/Great-Lakes-Information-2/Water-Level-Data/)，并说明赛题方在公制换算后调整过数据。这里使用赛题附件版本。

工作簿 SHA-256 为 e853fc4f090df40e8bd19beda511a4d6a96376e74346d73dd5759cafcbc1cfd0。

[演练代码](demo.py) 展开 2000 至 2022 年的 276 个水位，选择 2017 年 1 月至 2022 年 12 月的 72 个月滚动评价。每月的日期用当月 1 日标识。actual 来自赛题实测序列，predicted 和 baseline 由演练生成。每一步假设上月实测已经公布，只预测下一个月。实际业务若有发布延迟，须相应调整可用信息。

- 基线直接沿用上月水位。
- 模型从过去十年中，取同一月份相对前一个月的水位变化，求平均后加到上月水位上。预测某年 1 月时使用以往各年 1 月与前一年 12 月之差。
- 季节缩写 DJF、MAM、JJA、SON 分别表示 12 至 2 月、3 至 5 月、6 至 8 月和 9 至 11 月，每组 18 条。T1 至 T4 是四个连续的时间窗口，每段也是 18 个月。

| 比较范围 | 模型 MAE（米） | 基线 MAE（米） | 可以写进结果的事实 |
| --- | ---: | ---: | --- |
| 全部 72 个月 | 0.0881 | 0.1210 | 平均绝对误差低约 27.15%，模型在 42 个月误差更小 |
| T4，2021 年 7 月至 2022 年 12 月 | 0.0960 | 0.0811 | 最后一段模型误差反而高约 0.0149 米，平均优势没有贯穿每一段 |

这组数据说明为什么要看末段和逐行结果。序列有时间依赖，不能据普通 t 区间的正负判断改进显著。水位基准面也会影响百分比误差，正文优先用米或厘米表示 MAE。这项练习只回答预测表现，未评价水量控制政策或下游影响，不能替代 D 题的完整模型。

可参考的英文写法如下。

> For 72 one-month forecasts of Lake Ontario water levels from January 2017 through December 2022, adding the mean same-month change from the previous ten years reduced mean absolute error from 12.10 cm to 8.81 cm relative to carrying the previous month's level forward. Over the final 18 months, the ordering reversed. The adjusted forecasts averaged 9.60 cm of absolute error, compared with 8.11 cm for the persistence baseline.

已缓存题目工作簿时可用第一条命令从原始附件重建演练。第二条命令使用随附样本测试程序。没有原始附件时会跳过依赖工作簿的测试。

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m lab.demo
.\.venv\Scripts\python.exe -X utf8 -m unittest lab.test_lab -v
~~~

## 4　如何读结果和排查错误

**输入规则**　支持 .csv、.tsv、.xlsx。优先识别 UTF-8、含 BOM 的 UTF-8 或 UTF-16，UTF-8 解码失败再试 GB18030。CSV 兼容逗号、分号和制表符。Excel 默认读第一个可见的数据工作表，默认信任公式的已存结果，公式不会运行。单元格格式、图表和文本框中的信息不会进入计算。表头前的单列说明可自动跳过，仍需确认识别的 header_row。输入须为矩形单表，限制为 50 MiB、25 万行、1,000 列和 300 万格，单组标签最多 1,000 种，分组与目标组合最多 5,000 种。

**数据质量**　先去单元格两端空白。全空行跳过，其他行保留。完全重复按原始列去首尾空白后计算，第一次出现不计重复。空字符串、NA、N/A、NaN、None、Null、部分 Excel 错误值、缺失、无数据、长破折号或双短横视为缺失。若 NA 表示北美等类别，应先改用无歧义标签。零是有效数据。分组中缺少标签会另列为一组。程序不自动插补、删除异常值或去重。

**数值识别**　未指定字段至少 80% 的非空值可转数值才自动作定量摘要。前导零或超长整数按可能的标识保留为文本。强制数值列无法解析的非空值进入 flags.csv，tidy.csv 在这些位置留空。大于 10 的 100 次方的绝对值不参与计算。百分数字符串换算为比例，同列混用百分数和裸数字须人工统一。导出会保护可能被电子表格误作公式的文本，在其前加单引号。Excel 打开 CSV 时如需保留前导零，请以文本列导入。

**不确定性**　按线性插值求四分位数。至少四个数值才标记低于 Q1 − 1.5 IQR 或高于 Q3 + 1.5 IQR 的点。均值区间按样本标准差和自由度 n−1 的双侧 95% t 临界值计算。n 小于 2 时不报标准差或均值区间。配对改善量对每行的两个绝对误差作差，再求均值和区间。两种区间均要求抽样结构合适，未校正多重比较。时间相关、同一对象重复测量或聚类时，需要按独立单位重抽样或分块分析。

**误差口径**　有基线就只在实测、预测、基线三者都可用的行上比较。若只缺基线，残差表仍显示可算出的模型误差，paired 为 False。MAE 和 RMSE 都用原始单位，后者对大的误差更敏感。R² 以当前配对实测均值为参照，允许负值，实测为常数时不报。MAPE 忽略实测恰好为零的行并给出分母，接近零时也可能不稳定。改善量等于基线 MAE 减模型 MAE，改善率以基线 MAE 为分母，分母为零时留空。胜负计数将浮点舍入精度范围内的差异归为平局。

**时间与泄漏**　推荐 ISO 日期或同一量纲的数字时间。含时区的日期转为 UTC，未标注时区的日期按 UTC 读取。纯时刻以 1970-01-01 为参考日，不能跨午夜推断日期。时间窗口对全表有效的不同时点排序后近似等分，同一时点始终同窗，缺失或无法识别的时间仅排除于时间诊断。程序识别 split、subset、partition、data_split、数据划分、数据集划分、划分中的首个字段，检查 train 和 test、val 等标签的时间先后。切片不会重训模型。疑似事后特征、目标副本、完美预测和训练时间交叠仅作为复核线索。预测时点、标签窗口、特征来源、归一化和调参过程仍需核验。

## 5　把离线事实交给本地 AI

prompt.txt 默认不含逐行观测和完整文件路径，但保留字段名与部分组名，也可能含很小分组的摘要。先确认其中没有个人标识。将任务说明和事实包一起交给本地模型，遇到省略的切片可附 metrics.csv 中对应记录。以下三种任务适合分开运行。

> **数据复核**　按缺失、异常、重复、单位、时间顺序和预测可用性逐项写核对表。每项引用具体字段与观测数。分开列出已发现的问题和仍需查原始实验记录的问题。不要把某条异常自动归为错误，不要代替我决定删除。

> **结果初稿**　先用中文写一句最重要的定量结论，再用不超过 120 个英文单词写 Results。写明配对样本量、基线、误差单位、比较方向和一个相反或较弱的切片。有训练与测试混合时先报告独立标记的测试段。在事实包不足时列出缺少的证据，不要猜测切分方式、显著性或因果。

> **事实核对**　逐句对照我附上的英文初稿和离线统计。给出原句、可核对的字段、重新计算的值、是否需要改写。检查分母、单位换算、正负号、四舍五入、时间范围和是否把平均优势误报成每组均有效。保留没有问题的句子。

## 6　方法核对与延伸阅读

- NIST 提供[均值 t 区间](https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm)和[箱线图围栏](https://www.itl.nist.gov/div898/handbook/eda/section3/boxplot.htm)的定义、适用条件与解释。
- Hyndman 与 Athanasopoulos 的在线教材讲解[预测误差及百分比指标局限](https://otexts.com/fpp3/accuracy.html)和[滚动预测起点验证](https://otexts.com/fpp3/tscv.html)。
- scikit-learn 的[常见错误与数据泄漏](https://scikit-learn.org/stable/common_pitfalls.html)说明怎样把预处理限制在训练数据内。
- openpyxl 的[工作簿读取说明](https://openpyxl.readthedocs.io/en/stable/tutorial.html)解释只读模式和公式已存结果的局限。
