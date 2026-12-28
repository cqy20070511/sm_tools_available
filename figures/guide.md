# 美赛科研绘图工具

**先打开 [离线画廊](gallery/index.html)。** 这里有 19 种图型、7 种风格和 133 张本地样图。点图可查 CSV、英文字段、参数与复现命令，选择 AI 任务可生成中文提示词。画廊可以直接双击打开。它只展示样图和生成文字，不会上传资料。自己的 CSV 可用项目工作台或下方命令绘制。

| 我现在需要 | 入口 |
| --- | --- |
| 读完题面，不确定放哪几幅图 | [2024–2026 年 A–F 题的 54 个具体选择](cases.md) |
| 看图型、改配色、生成提示词 | [离线画廊](gallery/index.html) · [图型和风格数据](catalog.json) · [六类任务模板](prompts.json) |
| 让 Codex 用现有模型输出作图 | [绘图技能](mcm-figures/SKILL.md) · [实战提示词](mcm-figures/references/prompts.md) |
| 查原图来源、变换和数据依据 | [数据来源与案例](sources/attribution.md) · [规范、开源库与 AI 技能](research.md) |
| 查看排版后的大字号样例 | [大字版清单与核验说明](qa/index.md) · [四图预览](qa.png) |

## 一分钟跑通

下面均从项目根目录在 PowerShell 执行，使用已配置的虚拟环境。出图依赖 NumPy、pandas、Matplotlib 和 Pillow，PDF 检查另需 PyMuPDF。无需 LaTeX、在线图床或 API 密钥。

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m figures --list
.\.venv\Scripts\python.exe -X utf8 -m figures --chart residual --describe
.\.venv\Scripts\python.exe -X utf8 -m figures --demo --chart residual --style journal --paper
~~~

打开 `output/figures/residual-journal.pdf`。该示例把 2002 年寿命按原值延用到 2007 年。对于 142 国持平预测，平均残差为 +1.3125 年，具体口径见 [回测记录](sources/attribution.md)。练习解释为何高寿命地区的误差与低寿命地区表现不同，再去调查潜在变量。不能由残差图直接断定成因。

## 换成自己的数据

试用 [分组折线输入](samples/line.csv)。复制到自己的分析目录，保留每行一个时刻与系列的长表结构，以实际列名替换映射值。未选择可选分组时省略该项。下方用已有样例演示真实 CSV 模式。

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m figures figures/samples/line.csv --chart line --style accessible --map x=year y=median group=continent --xlabel "Year" --ylabel "Life expectancy (years)" --note "Country medians by continent • Gapminder" --paper --stem life
.\.venv\Scripts\python.exe -X utf8 -m figures.audit output/figures/life.json --csv figures/samples/line.csv --width-mm 160
~~~

也能直接从脚本调用。这里提供的是一份已经包含区间上下界的表，工具不替你猜测区间的统计含义。

~~~python
from figures import render_chart
from figures.audit import audit_bundle

files = render_chart(
    "figures/samples/band.csv", "output/figures",
    chart="band", style="terrain",
    mapping={"x": "year", "y": "median", "low": "p10", "high": "p90"},
    xlabel="Year", ylabel="Life expectancy at birth (years)",
    note="Median and 10th–90th percentiles across 142 countries • Gapminder",
    paper=True, stem="life-percentiles",
)
report = audit_bundle(files["meta"], "figures/samples/band.csv", width_mm=160)
print(files, report)
~~~

### 与本项目的模型模板衔接

这是演练数据。以电量方程模板为例，输入功率和损耗系数是假设，结果不可当作设备实测或历年题目答案。每次分析都要另外说明设备、单位、参数来源和误差。

~~~python
from pathlib import Path
import pandas as pd
from methods import example, run
from figures import render_chart

dest = Path("output/figures")
dest.mkdir(parents=True, exist_ok=True)
rows = []
for watts in (2, 3, 5):
    params = example("ode")
    params.update(power=watts, points=101)
    out = run("ode", params)
    for t, e in zip(out["time"], out["state"]):
        rows.append({"hour": t, "energy": e, "load": f"{watts} W"})
path = dest / "illustrative-energy.csv"
pd.DataFrame(rows).to_csv(path, index=False)
render_chart(path, dest, chart="line", style="engineering",
             mapping={"x": "hour", "y": "energy", "group": "load"},
             xlabel="Time (h)", ylabel="Remaining energy (Wh)",
             note="Illustrative model output under constant loads",
             stem="illustrative-energy", paper=True)
~~~

## 哪个图型更合适

输入列中可增加未选用的标识列，便于事后追溯。括号代表可选项。选择 `--map` 后，可选项只读取显式映射的列。未提供映射时先按下表键名，再尝试画廊样例列名。建议总是显式给映射。

| 键名 | 所需字段 | 方法与限制 |
| --- | --- | --- |
| line | x, y, (group) | 同一系列中 x 唯一且至少两点。可用数值或 YYYY-MM-DD 日期。按 x 排序后连接真实行，缺期需先检查和分段。 |
| band | x, y, low, high, (group) | 给定下界 ≤ 中心 ≤ 上界。最多三组。少量重叠时才适合同图。 |
| scatter | x, y, (group) | 每行一点，分组同时用点形和颜色。 |
| bar | label, y | 一类一行，从零开始、按值排序，保留负号。 |
| interval | label, y, low, high | 横向点和区间。输入应满足下界 ≤ 点值 ≤ 上界。 |
| paired | label, a, b | 按 b−a 排序，两列名直接进入图例。 |
| box | group, y | 箱体为中间 50%，须线用 1.5 倍四分位距规则。叠加原始观测，样本较少时提示。 |
| ecdf | y, (group) | 横坐标用 y 的取值，纵坐标为各组内不超过该值的比例。只接受完整观测。 |
| hist | y | Sturges 等宽分箱，展示频数。元数据记录箱边界和计数。 |
| heatmap | x, y, z | 每个行列组合唯一，按首次出现顺序排列。缺格标 ×，正负并存采用对称范围。上限 20 × 20。 |
| hexbin | x, y | 每格计数。无权重、无空间投影。格数随样本量调整，跨图比较要固定分辨率。 |
| parity | actual, pred, (group) | 同范围、等比例对角线。元数据含平均绝对误差、均方根误差和平均有符号残差。 |
| residual | actual, pred, (group) | 残差 = 真实值 − 预测值。正值表示低估。 |
| calibration | prob, actual | 实际结果为 0/1，概率为 0 到 1。分 10 个等宽箱，右端 1 归末箱。记录箱统计和 Brier 分数。 |
| pareto | x, y | 两个目标同时最小化。先由使用者提供可行解。元数据保留非支配点的原始数据行位置，从 0 开始。 |
| tornado | label, low, high | 输入降低和提高时的**输出相对基准变化**。保留符号，可反向。工具按两端输出差的绝对值排序。 |
| route | x, y, step, (group) | 平面坐标轴等比例，按访问序号连接。方块起点，菱形终点，闭合路线的末点应回到起点。 |
| flow | source, target | 有向无环依赖。最多 18 个节点、10 层，每层至多 4 个节点或跨层通道。长标签请用短名称。 |
| sankey | source, target, weight | 两列非负流量，同对节点多行求和，零流量不绘制。最多 6 个来源、8 个去向，极小节点需改表。 |

**输入检查。** 支持带表头的 CSV、分号或制表符分隔的文本，优先 UTF-8，也支持 GB18030 和带 BOM 的 UTF-16。单文件上限 40 MiB、25 万条非空记录、1,000 列。空行略过。已映射字段不得缺值，数值列应清除千分位符、单位和百分号。横轴日期不要与数字混用。多系列通常最多六组。复杂的地图、时间递归图、多层流量或加权密度请另写绘图代码。

## 风格与导出

正文先看 `journal` 或 `accessible`，政策建议可试 `policy`，环境与空间问题可试 `terrain` 或 `engineering`。用 `mono` 检查黑白印刷，`night` 用于屏幕演示。所有样式均可组合全部图型。若需保持相同变量跨图同色，先按统一分组顺序整理输入，再逐图核对图例。

- 程序默认输出 300 dpi PNG、带可编辑文字的 SVG、嵌入字体的 PDF 和同名 JSON。超过 5,000 个点的部分散点层会在矢量图中栅格化，详看 JSON。SVG 依赖接收设备的字体。不同数据请改 `--stem` 或输出目录，同名文件会更新。
- [COMAP 说明](https://contest.comap.com/undergraduate/contests/mcm/instructions.php) 对论文使用英文、字体可读且至少 12 pt 有要求。画廊和默认输出供快速预览。正式使用可加 `--paper`，将源图文字放大到至少 12.5 pt，再检查插入后的最终文件。正文已有图题时省略 `--title`。详读 [AI 政策](https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf) 并对照当年说明保存所需记录。
- `figures.audit` 核对给定 CSV 与同名输出文件的 SHA-256，读取 PDF 的排版尺寸与字体，估算指定插入宽度下的字号和 PNG 分辨率。字节一致只能证明和留档相同。它无法自动判断来源真实、模型合理性、测量误差、图意是否夸大或最终文档是否合规。
- 用 Word 时可插入 SVG 后导出 PDF 再核对。LaTeX 可用 `\includegraphics[width=160mm]{output/figures/life.pdf}`，前提是版心足够宽及字号检查通过。PDF 生成后检查 100% 缩放与打印预览，尤其看边缘数字、浅灰线、英文负号和分组点形。

## 实现和复验

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest figures.test_figures -v
.\.venv\Scripts\python.exe -X utf8 -m figures.make_samples --all-styles
~~~

第一条命令核对样图和数据、指标、输入异常及改动检测。第二条会从已留档源表和固定模拟参数**重建并覆盖**内置样例，普通使用无需执行。画廊各图型均有一个推荐风格的 SVG 与 PDF，其余风格提供 PNG 与参数 JSON。绘图命令可为任意组合重新导出三种格式。
