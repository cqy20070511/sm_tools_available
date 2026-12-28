# 文字生成论文示意图

在工作台里选图型和配色，填入一句话、一串步骤或多行关系。先检查预览中的箭头，再把 PDF 或 SVG 放入论文。同次输出的 JSON 可以复用和改稿。绘图引擎在本机绘制线条、图标和文字，无需下载生图模型或调用外部服务。

## 选一张图开始

| 要解释的内容 | 图型 | 关键读法 | 可编辑示例 |
| --- | --- | --- | --- |
| 研究如何推进 | flow 研究流程图 | 每种方法对应哪项输入、处理和检验 | [源文件](examples/flow.json) · [SVG](examples/flow.svg) · [PDF](examples/flow.pdf) |
| 哪些假设把变量连起来 | mechanism 作用机制图 | 正负号表示假设方向，大小另靠实验验证 | [源文件](examples/mechanism.json) · [SVG](examples/mechanism.svg) · [PDF](examples/mechanism.pdf) |
| 何时更换方法 | branch 条件分支图 | 分支标签要互斥，并覆盖预期情况 | [源文件](examples/branch.json) · [SVG](examples/branch.svg) · [PDF](examples/branch.pdf) |
| 决策怎样使用后续信息 | feedback 反馈回路图 | 读更新方向、时间顺序和返回条件 | [源文件](examples/feedback.json) · [SVG](examples/feedback.svg) · [PDF](examples/feedback.pdf) |
| 一幅图说明问题和方法 | abstract 图形摘要 | 用 3–4 幅插图连起研究对象、方法和交付 | [源文件](examples/abstract.json) · [SVG](examples/abstract.svg) · [PDF](examples/abstract.pdf) |

### 研究流程图

![从原始观测到稳健预测](qa_flow.png)

~~~text
标题：从原始观测到稳健预测
观测数据 | 统一时区与量纲 -> 质量控制 | 仅用训练期估计缺失值 -> 模型拟合 | 季节基线与候选模型 -> 滚动验证 | 按时间划分测试窗口 -> 区间预测 | 汇报覆盖率与区间宽度
~~~

只输入“先收集降水数据，然后检查缺失值，最后评估积水风险。”也能出图。中英文句子会尝试按换行、标点和顺序词拆分。标签需要精确控制时，每条路径写一行，使用箭头标明顺序。多个步骤同名就会合并，建模与复算两处需要同样名称时，可用下方 JSON 为它们分配不同 ID。

### 作用机制图

![城市雨洪的假设作用路径](qa_mechanism.png)

~~~text
标题：城市雨洪的作用路径
说明：实线表示假设的影响方向，正负号表示同向或反向变化
降雨强度 -[+]-> 地表径流
不透水面积 -[+]-> 地表径流
植被覆盖 -[−]-> 地表径流
地表径流 -[+]-> 积水风险
排水能力 -[−]-> 积水风险
~~~

关系清晰时也可输入“植被覆盖抑制地表径流，地表径流加剧积水风险”。遇到条件、交互或双重否定，建议直接写关系标签。图中因果方向来自输入，请给每条重要关系准备数据、理论依据或反例。

### 条件分支图

![验证集划分条件](qa_branch.png)

~~~text
标题：如何划分验证集？
观测是否有时间顺序？ -[有]-> 按时间切分 -> 滚动验证
观测是否有时间顺序？ -[无]-> 同一对象重复出现？
同一对象重复出现？ -[是]-> 按对象分组
同一对象重复出现？ -[否]-> 随机分层抽样
~~~

也可使用“如果数据完整，则直接拟合，否则先处理缺失值”。没有任何箭头的多行列表在分支模式下默认首项为共同起点，其余并列。这张图只演示如何组织判断。例如同一对象同时有时序与组别限制，应结合两种切分约束，按题目调整。

### 反馈回路图

![闭环调度的更新方向](qa_feedback.png)

~~~text
标题：闭环调度
说明：在线决策流程
监测需求 -[观测]-> 更新预测 -[估计]-> 生成方案 -[约束]-> 执行调度 -[反馈]-> 监测需求
~~~

若选择反馈回路图并输入单一路径，程序会自动连接末项与首项并提示复核。显式分支不会盲目补边。简单小环使用环形布局，有多路分支、回边或长连线标签时改用分层布局，虚线标记返回路径。请说明反馈时滞和终止条件。

### 图形摘要

![面向洪涝响应的英文图形摘要](qa_abstract.png)

~~~text
Title: Evaluating flood response plans
Satellite imagery | Map exposed areas -> Runoff model | Route water across the catchment -> Scenario comparison | Weigh costs against resilience -> Decision brief | Specify when to revise the plan
~~~

这类图适合展示方法和用途。涉及准确率、预测区间、误差、收益等数值时，另用自己的原始数据和计算输出绘制数据图。示意图引擎不会产生定量实验结果，用户输入的数字会按原文展示，仍需自行核实证据。

## 配色与导出

| 配色 | 适合场景 |
| --- | --- |
| ocean 深海青 | 通用方法、工程技术 |
| forest 松木绿 | 环境生态与资源 |
| ember 陶土橙 | 风险提示与政策对比 |
| iris 鸢尾紫 | 预测迭代与算法 |
| mono 黑白印刷 | 黑白复印和窄栏 |
| accessible 蓝橙高对比 | 投影演示或希望加强对比的正文。涉及判断时保留文字和符号 |

- PDF 的文字可搜索，图形为矢量，适合 LaTeX。SVG 已将字体转为轮廓，换机器也便于维持版式。PNG 用于快速插图和在线预览。四个文件共用同一个随机后缀，重复出图不会覆盖先前的版本。
- 每图 1–18 个节点、至多 30 条边。节点名 100 字符以内，说明 140 字符以内，连线标签 32 字符以内。限制内的长标签也可能影响可读性。若篇幅紧，先删解释性从句，数值解释可放图注。
- 普通描述最多 7000 字符。标题用“标题：”或“Title:”，副标题用“说明：”或“Subtitle:”。箭头支持 ->、→、<-、↔，关系标签写作 -[条件]->。英文符号 | 或中文符号 ｜ 分隔名称和补充说明。
- 中文优先选用本机微软雅黑、等线，缺少字体时会给出提示。罕见字符和表情可改为文字。插入论文后按最终栏宽查看小字、灰阶对比和箭头方向。若多条边在狭窄位置交叉，可增加中间节点或分成总图和局部图。

## 如何编辑和复现

将某次输出的 JSON 修改后粘回输入框，选择希望使用的图型和配色再生成。命令行读取 JSON 时默认沿用其中的 kind 与 style。Python 函数和工作台以当前传入的图型和配色为准。JSON 边按原样保留，切换图型不会改动已编辑的关系。

~~~json
{
  "version": 1,
  "kind": "flow",
  "style": "ocean",
  "title": "Runoff study",
  "subtitle": "",
  "nodes": [
    {"id": "r", "label": "Rainfall", "detail": "Hourly observations", "icon": "water"},
    {"id": "m", "label": "Runoff model", "detail": "Inspect boundary conditions", "icon": "runoff"}
  ],
  "edges": [
    {"source": "r", "target": "m", "label": "input"}
  ]
}
~~~

每个节点的 id 必须唯一，使用英文字母、数字、点号、连字符或下划线。修改 label 不会改变边的指向。source 和 target 引用 id。icon 默认为 auto，可替换为以下图标。

| 用途 | 图标键名 |
| --- | --- |
| 数据与研究方法 | data、filter、sample、model、forecast、verify、document |
| 机制与决策 | map、balance、cycle、branch、clock、gear、layers、flag、risk、neutral |
| 自然和城市 | water、leaf、city、runoff、drain |

文字解析默认关闭模型。勾选本地模型后，程序最多请求一次 app.ai.ask 提取有序短语，只采用能与原文顺序匹配的片段，连线由图型或已写明的箭头决定。若模型不可用、出现外加内容或输入超过 3000 字符，会转为本地规则并提示。明确的箭头和说明优先，编辑已有 JSON 时不调用模型。模型调用日志记录输入、输出与耗时。含个人信息的日志应妥善保存。论文中按目标届次的要求披露 AI 使用情况。

### 从项目根目录运行

~~~powershell
.\.venv\Scripts\python.exe -m artwork "观测数据 -> 清洗 -> 训练 -> 验证" --style forest
.\.venv\Scripts\python.exe -m artwork --example feedback --style iris
.\.venv\Scripts\python.exe -m artwork --input artwork/examples/abstract.json --style mono
.\.venv\Scripts\python.exe -m unittest artwork.test_artwork -v
~~~

~~~python
from artwork import generate

job = generate("标题：物种相互作用\n植物 -[供给]-> 食草动物\n食草动物 -[取食]-> 植物",
               "output/artwork", kind="feedback", style="forest")
print(job["files"], job["warnings"])
edited = job["spec"]
edited["nodes"][0]["icon"] = "leaf"
second = generate(edited, "output/artwork", kind=edited["kind"], style="mono")
~~~

返回对象含 files、spec、warnings、log 四个字段。files 依次为 PNG、SVG、PDF、JSON 的绝对路径。log 在没有模型调用记录时为 null。图型、配色和样例来自 [catalog.json](catalog.json)。运行 python -m artwork.make_examples 可重建本页附图及 examples 中的文件。
