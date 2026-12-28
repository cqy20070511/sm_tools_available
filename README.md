# 美赛工作台

## 从 GitHub 安装

建议使用 Python 3.11 或 3.12。首次下载后，在项目根目录执行以下命令。

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -X utf8 workbench.py
```

进入 **Skill 中心** 可按比赛任务选择工具。用 **任务组装器** 添加算法、样图、写作材料和自己的附件，导出 ZIP 后让 Agent 先读 AGENTS.md。第三方 Skill 的版本、来源和许可见详情及各自下载包，使用前请核对依赖。

仓库提供自制导读、算法讲义、论文索引、可迁移英文表达和科研绘图样例。以下使用说明也涵盖本地完整版。论文全文、获奖论文原图、逐句英汉语料、真题原件与官方附件、模型权重和私人记录未随仓库分发。可按 [论文库说明](library/README.md) 获取公开稿。可选语义编码器用 `python tools/fetch_encoder.py` 安装。真题采集与文本整理工具为 `tools/collect_problems.py` 和 `tools/build_corpus.py`，运行会更新本地索引，请先备份。团队版详见 [部署说明](团队版使用与部署.md)。

## 本机使用

在本机双击 **启动美赛工作台.cmd**，保留运行窗口。浏览器会自动打开空闲的本机端口，从 8765 开始寻找。若已经启动，重复双击会打开已有服务。按 Ctrl+C 或关闭自己启动的运行窗口即可停止。使用本机项目附带的 .venv，无须先配置 API 密钥。

页面上方的 **Ctrl K** 可以查赛题、算法、论文、队号、模板、项目技能和外部资料。历史记录可重新打开报告和下载文件。计算在本机进行，跳转到 COMAP、GitHub 和其他外部来源时需要联网。

## 先把一道题讲明白

在「历年真题」选择年份和题号，可以查看原文、附件和已有中文导读。

队友说用「多元线性回归」时，在「算法解析」搜这个名字。先读食堂为什么要同时知道预约量和气温，再跟着数字算一遍。改动预报温度，看预测平均销量和单日销量区间怎样变化。写作前，打开「直接看论文写法」核实数据和验证方式，将教学情景换成比赛的真实证据。课堂互动沿用例题，运行代码模板使用独立输入。

要发给队友一起读，可用[美赛读题与算法讲义](guide/美赛读题与算法讲义.html)。这一个 HTML 含 148 道真题导读、85 篇算法讲义、公式字体与互动算例，可直接用浏览器打开，不需要启动工作台。原题、参考来源等外部链接需要联网。文件不包含任何用户工作记录、上传稿或论文原件。

## 先试一次自动诊断

1. 在「论文比对」点「试跑英文短稿」。这份虚构的[初稿](writing/tennis-v1.txt)把网球势头直接写成因果关系，也缺少误差和基线。
2. 查看修改清单。P1 优先检查证据和任务缺口，P2 核实论证与章节安排，P3 修改冗词。先定位原句，再用页码打开参照稿查看方法。勾选表示你已检查，进度保存在当前浏览器。方括号标记需要从本队结果补入的证据。
3. 回到「论文比对」，点「试跑修订片段」，在「复查改稿」选择 tennis-v1.txt。比较两版仍存在、新出现、未再命中的提示。[修订片段](writing/tennis-v2.txt)引用[2024 C 实验复盘](methods/studies/2024C/README.md)里的真实回测数值，只演示一个子问题。提示减少并不能证明整篇合格。
4. 在「格式与排版」点「试跑问题 PDF」。这是一篇[刻意留错的三页虚构练习稿](writing/demo.pdf)，试着从 p.2 找到字号和页眉问题，再看第 3 页的报告边界。[2027 交卷核对表](writing/format.md)列出了检查器的能力与限制。

## 备赛流程

| 入口 | 输入与输出 | 建议先看 |
| --- | --- | --- |
| 历年真题 | 按年份和题号浏览原题、附件与已有中文导读 | [离线读本](guide/美赛读题与算法讲义.html) |
| 题型指南 | 按 A–F 了解重点、难点、交付物与验证方式。旧题按具体工作理解 | [题型资料](methods/types.json) |
| 算法解析 | 85 篇通用原理讲义，含公式推导、符号说明、验证和中英文方法段。另有 6 个互动算例和 45 个试算模板 | [离线读本](guide/美赛读题与算法讲义.html) · [模板用法](methods/README.md) · [四题实战](methods/studies/README.md) |
| 实验数据 | CSV、TSV、XLSX，核查缺失、异常、分组、时间、预测与基线。导出整理表、残差和中英文报告 | [数据指南](lab/README.md) · [示例报告](lab/example/results/report.md) |
| 科研生图 | 按题型或关键词筛选 56 种图型、211 个构图示例（含配色共 414 张样图）。点击样图查看适用数据、应用举例、外观 Skill 和 GitHub 资源，支持下载参考图与 SKILL.md 压缩包 | [画廊](figures/gallery/index.html) · [图型指南](figures/guide.md) · [文字示意图语法](artwork/README.md) |
| 优秀论文库 | 713 条奖项记录、45 本机公开稿、44 英文分析稿、12 篇精读、222 条早年阅读线索 | [全文与索引](library/index.html) · [样本说明](library/README.md) · [精读](library/close_reading.md) |
| 中英表达库 | 自由输入中文，直接检索 17,599 处搭配、1,953 条提炼句式与 413 组整理写法。可由本地模型结合原意拟写英文、指定搭配改写。含 8,448 条双语原句与 85 组算法段落 | [风格分析与用法](writing/表达库指南.md) · [中英句对 CSV](writing/中英表达对照.csv) |
| 论文比对 | 英文 PDF、DOCX、TeX、MD、TXT 或粘贴。默认同题型匹配，也可只选 O 奖或指定原稿。关联历史题后逐问定位 | [比对技能](skills/mcm-review/SKILL.md) |
| 格式与排版 | 在最终 PDF 查页数、文件名、身份、页眉、字号、叠字、图像、留白等。纯文本不能判定实际分页 | [官方 Word 首页](writing/official/MCM-ICM_Summary.docx) · [LaTeX 骨架](writing/starter.tex) |
| 英文修改 | 逐段标注空话、过强断言、冗余表达。可选本机生成模型改写，检查数字和引文变化 | [英文练习](writing/english.md) · [备忘录](writing/memo.md) |
| 资料与技能 | 65 个外部入口与本地模板、报告和 7 个项目技能 | [来源清单](docs/resources.tsv) · [算法来源](methods/sources.md) · [图表来源](figures/research.md) |
| AI 使用报告 | 选择本机生成模型记录、补录其他工具和人工核实过程。依据真实使用情况整理文内引用和文末报告 | [官方政策原件](writing/official/Contest_AI_Policy.pdf) |

## 使用边界

- [COMAP 2027 规则](https://www.contest.comap.com/undergraduate/contests/mcm/instructions.html)和当届题目优先。官方 TeX 原件的可见年份与注释曾不一致。使用前检查实际 PDF 首页、控制号和题号，删除模板中的所有占位内容。赛中是否可引入外部数据必须逐题判断。不要向队外公开、转发或求解当届题目。
- 历史题有研读标签。新题采用本地编码器、已训练的排序和句段分类模型以及规则。148 题的整理无法覆盖未来题型，尤其要复核可选事项。题目扫描件仅前 12 页在文字过少时尝试中英文 OCR。论文比对需文字层。公式、图内文字、脚注、跨栏及表格可能丢失。
- 库内记录按年份、题号、控制号核对。可比对的 44 篇含 9 篇 O、26 篇 F 和 9 篇 M，只有自愿公开的英文稿，可能与提交版有差别。默认从 2016 年起的 43 篇中选择，2014 C 可手选。英文规则关注表达功能，正文每类措辞提示最多列 4 个不同例句。题面定位最多扫描前 640 个符合长度的英文句段。标题、词语和语义匹配都可能误报。请核对出处，避免照搬句子或为接近样本而堆图、堆字。
- 科研生图页只提供选图与提示词。外观 Skill 只控制视觉呈现。把参考图和 SKILL.md 交给 Agent，另行提供绘图需求。期刊与 GitHub 原图按附带来源和许可使用。获奖论文版式均为模拟数据重绘。参考图中的演示数字不能用于论文，须核对原始数据、单位、图例与因果含义。
- 默认无需生成式模型。本机 Ollama 已运行时可在部分模块选择已安装的本地模型。大模型可能需数分钟；只用明确提供的原始证据核查输出，尤其留意否定、单位和方向。若英文改写更动数字或引用，候选文件名会标出 needs-review。语言编辑以明确论证和保留证据为目标。工具使用应如实披露。
- 服务只监听 127.0.0.1，供个人可信设备使用。页面不自动上传稿件到外部。临时上传文件在请求结束后清理，**报告、摘录、缩略图、生成模型请求及输出可能长期保存在本地 output 目录**。分享报告前检查隐私，勿把整个目录公开。工作记录显示最近 80 项，早期文件仍在磁盘。离线运行失败或使用外部工具的记录需要另行补录。美国劳工统计局和人口普查局两个数据入口在自动核查时受限，其他外部链接也可能变化。

## 项目技能

在项目内按任务阅读对应 SKILL.md，或给助手指定本地路径。技能引用本项目程序和资料，没有修改计算机上其他项目的全局配置。

[拆题](skills/mcm-problem/SKILL.md) · [建模](methods/mcm-modeling/SKILL.md) · [实验](skills/mcm-results/SKILL.md) · [科研绘图](figures/mcm-figures/SKILL.md) · [论文复核](skills/mcm-review/SKILL.md) · [英文润色](skills/mcm-edit/SKILL.md) · [排版检查](skills/mcm-layout/SKILL.md)

## 本机命令与迁移

在项目根目录的 PowerShell 中运行。通过 tools/work.py 创建的报告也能在网页的工作记录里打开。

~~~powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 workbench.py --no-browser --port 8766
~~~

在另一个窗口中可独立运行以下命令。把输入路径替换为自己的草稿或数据。

~~~powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 tools\work.py problem --key 2025C
& $py -X utf8 tools\work.py review writing\tennis-v1.txt --question 2024C
& $py -X utf8 tools\work.py layout writing\demo.pdf --problem D
& $py -X utf8 methods\run.py ode
& $py -X utf8 -m unittest tests.test_workbench tests.test_lessons tests.test_fallback tests.test_writing lab.test_lab figures.test_figures artwork.test_artwork methods.test_models
~~~

算法讲义的正文在 `methods/principles/`，折叠算例在 `methods/lectures/`。正文可独立阅读、打印或导出为 Markdown。使用“复制全部公式”可得到按推导顺序排列的 LaTeX 公式。中英文方法段按讲义中的算法版本撰写，引用前请确认实际使用的变量、估计方法、参数和验证步骤。

更新讲义或导读后，可用 `tools/build_reader.py` 重新生成离线读本，`node tools/check_lessons.cjs` 逐条检查 KaTeX 公式。

本机使用 Python 3.12。迁移时使用 requirements.lock.txt 新建环境，需要保留本地语料、模型、OCR 语言数据和有权阅读的论文缓存。Git 忽略了 .venv、app/e5 的权重、corpus/raw、corpus/text、library/output 及个人工作记录。仅复制受版本管理的代码将缺少这些文件。

~~~powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.lock.txt
& $py -X utf8 tools\fetch_encoder.py
~~~

仅在资料缺失时按需用 tools/collect_problems.py 和 tools/build_corpus.py 重新获取并提取题面，核对哈希、OCR 及附件。论文缓存恢复见[论文库说明](library/README.md)。公开源有变化时可能无法完全重建。工作台不依赖 library/tmp 中的研究临时文件。
