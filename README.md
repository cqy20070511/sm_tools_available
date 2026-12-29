# 美赛工作台

## 部署到 Netlify

将本仓库的 `main` 分支导入 Netlify 即可。根目录 `netlify.toml` 已指定构建和发布目录，无需登录系统、后端地址或模型密钥。详见[静态网站部署与手动发布](团队版使用与部署.md)。

网页版在浏览器中检索公开资料、组装任务、导出 ZIP 和做基础复核。任务组装器的 **复制 MCP 任务** 会带上你选的资料编号、任务要求与笔记，交给接入了 [本地 MCP](docs/mcp.md) 的 Agent 即可直接取用。文件内容需另行提供。只浏览网页或下载任务包无需安装 Python。

## 从 GitHub 安装本机版

建议使用 Python 3.11 或 3.12。首次下载后，在项目根目录执行以下命令。

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -X utf8 workbench.py
```

**让自己的 Agent 直接使用工作台**　用项目 Python 执行 `python -m pip install -r requirements-mcp.txt`，在 **Skill 中心 → 接入 MCP** 获取项目配置。新建会话后可以说“用美赛工作台调用论文比对 Skill，拿练习稿演示，指出原文和修订稿的差别”。Agent 能直接查阅 Skill、样图和配套材料，运行内置复核或在本机准备整套目录，省去手动下载和转交。详见 [MCP 接入与使用](docs/mcp.md)。

**手动分享任务包**　在 **Skill 中心** 按任务选择工具，到 **任务组装器** 调整顺序、补充要求并导出 ZIP。把解压目录交给自己的 Agent，让它先读 AGENTS.md。可以先选工具，之后再把题面、稿件和数据直接交给 Agent。第三方 Skill 的版本、来源和许可见详情及各自下载包，执行前请核对依赖。

仓库提供自制导读、算法讲义、论文索引、可迁移英文表达和科研绘图样例。以下使用说明也涵盖本地完整版。论文全文、获奖论文原图、逐句英汉语料、真题原件与官方附件、模型权重和私人记录未随仓库分发。可按 [论文库说明](library/README.md) 获取公开稿。可选语义编码器用 `python tools/fetch_encoder.py` 安装。真题采集与文本整理工具为 `tools/collect_problems.py` 和 `tools/build_corpus.py`，运行会更新本地索引，请先备份。团队版详见 [部署说明](团队版使用与部署.md)。

## 本机使用

在本机双击 **启动美赛工作台.cmd**，保留运行窗口。浏览器会自动打开空闲的本机端口，从 8765 开始寻找。若已经启动，重复双击会打开已有服务。按 Ctrl+C 或关闭自己启动的运行窗口即可停止。使用本机项目附带的 .venv，无须先配置 API 密钥。

页面上方的 **Ctrl K** 可以查赛题、算法、论文、队号、模板、项目技能和外部资料。历史记录可重新打开报告和下载文件。计算在本机进行，跳转到 COMAP、GitHub 和其他外部来源时需要联网。

## 先把一道题讲明白

在「历年真题」选择年份和题号，可以查看原文、附件和已有中文导读。

队友说用「多元线性回归」时，在「算法解析」搜这个名字。先弄清每个系数表示什么，再看残差平方和为什么能写成矩阵形式、最小值满足什么条件，以及哪些情况下没法得到唯一的估计。打开「算法知识网络」比较岭回归，核对特征是否共线、如何确定惩罚强度、怎样验证改进。写作时把变量、假设和验证结论换成本队真正使用的内容。

要发给队友一起读，可用[美赛读题与算法讲义](guide/美赛读题与算法讲义.html)。这一个 HTML 含 148 道真题导读、85 篇算法讲义、公式字体与互动算例，可直接用浏览器打开，不需要启动工作台。原题、参考来源等外部链接需要联网。文件不包含任何用户工作记录、上传稿或论文原件。

## 从选方法到验收 Agent 的交付

1. 在**算法知识网络**（`#knowledge/regression`）打开多元线性回归。点相邻的方法看换用它的条件，最多同时对照四种方法。把选型理由、讲义、Skill、样图和需要的论文定位加入任务包。
2. 在**论文结构拆解**（`#anatomy`）输入「使用遗传算法的获奖论文如何写收敛性分析？」或直接按题号、方法和写作环节筛选。选两到三篇对照，回到标注的页码确认作者怎样交代假设、连接各问和检验结果。只加结构笔记时，任务包不附原稿。
3. 打开**任务组装器**，写清要做的事、交付物和验收要求。在**研究档案**（`#kit/archive`）记录数据口径、符号、已核实的数值及出处、待办事项。导出 ZIP 后让 Agent 先读 AGENTS.md。要把可编辑的任务交给队友，保存版本后下载档案 JSON。档案含任务内容、笔记、资源引用和附件名，文件需另附。恢复前可预览，刷新页面后也会提醒补选附件。
4. 打开 **Agent 成果验收**（`#acceptance/random_forest`）点「试用样例」。报告声称 RMSE 为 0.12，检查器用测试集逐行复算得到约 1.633。换成自己的数据时，导入交付物和原任务要求，核对每条发现的证据、修改意见与未验证项。可以把复核记录加入任务包，或单独导出独立复核包，原始文件需主动勾选。

### 这些结果能说明什么

- 论文库共 713 条奖项记录，516 份原稿建立页码索引，共 13,723 页。45 份来自作者公开稿，471 份按汇编文件名对应，需核对版本。另 197 条保留出处线索。107 份用 OCR 补充标题定位，扫描页可能漏检，章节篇幅根据相邻标题估算。方法词在 77 种算法上有命中，是否实际采用须看原文。
- 共享的 [结构索引](library/anatomy-index.json) 只含页码、分类和统计信息，没有论文原文与原图。安装对应 PDF 后可用原文快读。缺少原稿时，仍可查页码、比较结构和导出笔记。只有维护完整本地语料时才需使用 `tools/build_anatomy.py` 重建索引。
- 验收在浏览器中处理文件。85 种方法均有针对性的核对项。数值复算取决于可识别的数据列，支持预测指标、TOPSIS 贴近度、马尔可夫转移行和、按种子分组的历史最优值等。专项表格可下载 CSV 示例。代码只做静态检查，图片内容、假设合理性和可复现性仍需人工核实。PDF 最多读取前 60 页文字层，XLSX 最多读取 12 个工作表，不能重算电子表格公式。
- 研究档案保存在当前浏览器中。分享档案、摘录、任务包与验收记录前，请先核对稿件授权和敏感内容。PDF 文字提取使用随项目提供的 PDF.js 6.5.438（[Apache-2.0](app/web/pdfjs-LICENSE.txt)）。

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
| 中英表达库 | 输入中文，在 1,953 条提炼句式、413 组改写与 85 个算法段落中选用英文表达。静态版可检索 17,096 处搭配，本机完整语料版有 17,599 处搭配和 8,448 条双语原句 | [风格分析与用法](writing/表达库指南.md) · 本地语料导出文件 `writing/中英表达对照.csv` |
| 论文比对 | 英文 PDF、DOCX、TeX、MD、TXT 或粘贴。默认同题型匹配，也可只选 O 奖或指定原稿。关联历史题后逐问定位 | [比对技能](skills/mcm-review/SKILL.md) |
| 格式与排版 | 在最终 PDF 查页数、文件名、身份、页眉、字号、叠字、图像、留白等。纯文本不能判定实际分页 | [官方 Word 首页](writing/official/MCM-ICM_Summary.docx) · [LaTeX 骨架](writing/starter.tex) |
| 英文修改 | 逐段标注空话、过强断言、冗余表达。可选本机生成模型改写，检查数字和引文变化 | [英文练习](writing/english.md) · [备忘录](writing/memo.md) |
| 资料与技能 | 65 个外部入口与本地模板、报告和 14 套工作台 Skill | [来源清单](docs/resources.tsv) · [算法来源](methods/sources.md) · [图表来源](figures/research.md) |
| AI 使用报告 | 选择本机生成模型记录、补录其他工具和人工核实过程。依据真实使用情况整理文内引用和文末报告 | [官方政策原件](writing/official/Contest_AI_Policy.pdf) |

## 使用边界

- [COMAP 2027 规则](https://www.contest.comap.com/undergraduate/contests/mcm/instructions.html)和当届题目优先。官方 TeX 原件的可见年份与注释曾不一致。使用前检查实际 PDF 首页、控制号和题号，删除模板中的所有占位内容。赛中是否可引入外部数据必须逐题判断。不要向队外公开、转发或求解当届题目。
- 历史题的导读和标签只针对对应题目。论文比对需文字层。公式、图内文字、脚注、跨栏及表格可能丢失。
- 库内记录按年份、题号、控制号核对。可比对的 44 篇含 9 篇 O、26 篇 F 和 9 篇 M，只有自愿公开的英文稿，可能与提交版有差别。默认从 2016 年起的 43 篇中选择，2014 C 可手选。英文规则关注表达功能，正文每类措辞提示最多列 4 个不同例句。题面定位最多扫描前 640 个符合长度的英文句段。标题、词语和语义匹配都可能误报。请核对出处，避免照搬句子或为接近样本而堆图、堆字。
- 科研生图页只提供选图与提示词。外观 Skill 只控制视觉呈现。把参考图和 SKILL.md 交给 Agent，另行提供绘图需求。期刊与 GitHub 原图按附带来源和许可使用。获奖论文版式均为模拟数据重绘。参考图中的演示数字不能用于论文，须核对原始数据、单位、图例与因果含义。
- 默认无需生成式模型。本机 Ollama 已运行时可在部分模块选择已安装的本地模型。大模型可能需数分钟；只用明确提供的原始证据核查输出，尤其留意否定、单位和方向。若英文改写更动数字或引用，候选文件名会标出 needs-review。语言编辑以明确论证和保留证据为目标。工具使用应如实披露。
- 服务只监听 127.0.0.1，供个人可信设备使用。页面不自动上传稿件到外部。临时上传文件在请求结束后清理，**报告、摘录、缩略图、生成模型请求及输出可能长期保存在本地 output 目录**。分享报告前检查隐私，勿把整个目录公开。工作记录显示最近 80 项，早期文件仍在磁盘。离线运行失败或使用外部工具的记录需要另行补录。美国劳工统计局和人口普查局两个数据入口在自动核查时受限，其他外部链接也可能变化。

## 项目技能

工作台提供 14 套可独立使用的 Skill，共 113 个随包文件。另有 49 个 GitHub Skill。按 **Skill 中心 → 常用组合 → 论文交付复核** 可以一次选择四个重点工具。按需从论文库添加参考稿或仅附结构笔记。论文原件、原始数据和用户稿件不会自动打进内置 Skill，排版包中的 demo.pdf 是自制练习稿。

| 操作 | 交给 Agent 的材料 | 收回什么 |
| --- | --- | --- |
| [成果验收](skills/mcm-acceptance/SKILL.md) | 原任务、代码、结果表及报告，已有审查批次可附回执 | 独立复算、证据缺口、整改要求及回执。脚本可按方法查 85 组核验依据 |
| [论文比对](skills/mcm-review/SKILL.md) | 草稿、明确选择的参照论文或定位线索，旧版和题面可选 | 逐项对照、原因与改法，含修订复查。内置 44 份英文稿的参照索引，不能代替原文 |
| [英文修改](skills/mcm-edit/SKILL.md) | 待改英文、术语和需要保留的证据 | 可替换净稿、修改说明、数字与语义保真清单 |
| [格式与排版](skills/mcm-layout/SKILL.md) | 最终 PDF、适用规则，修复时可附源文件 | 按物理页定位并人工核实的修复表与重导检查。脚本需要 PyMuPDF |

在以上模块勾选关注重点后，按 **整套加入任务包**。点击 **查看与编辑 Skill** 可改写本机副本、收藏、浏览脚本或模板。编辑后当前浏览器中的整包下载和组装器都会使用有效的自定义版本。只复制正文不会携带文件。研究档案保存所选 Skill 的自定义正文和关注重点，导入他人档案时请在恢复前核对指令。原版配套文件来自当前安装的工作台，可在导出的 manifest.json 核对版本。

每个 Skill 的相对路径以自己的 SKILL.md 所在目录为准。按需要读取 references/，用 assets/ 里的模板保存新的交付物。scripts/ 提供可以检查源码后运行的工具。大部分脚本使用 Python 标准库，处理 PDF 和实验数据时另见包内说明。浏览器组装不会安装依赖或执行下载的脚本。

其他任务可选 [读题与分工](skills/mcm-problem/SKILL.md)、[算法选择与组合](skills/mcm-selection/SKILL.md)、[建模推导与实现](methods/mcm-modeling/SKILL.md)、[实验复核](skills/mcm-results/SKILL.md)、[图表与外观迁移](figures/mcm-figures/SKILL.md)、[资料与引用](skills/mcm-sources/SKILL.md)、[论文结构拆解](skills/mcm-anatomy/SKILL.md)、[中英表达](skills/mcm-expressions/SKILL.md)、[AI 使用记录](skills/mcm-disclosure/SKILL.md)、[项目交接](skills/mcm-handoff/SKILL.md)。

维护者修改内置 Skill 时需核对 [配套文件清单](skills/catalog.json)。在仓库根目录运行 `python tools/build_workflows.py` 更新桌面版静态资源，`python tools/build_static.py` 生成纯静态网页版。可用 `python tools/build_workflows.py --check` 检查目录与资源版本。启动预览和 Playwright 后，运行 `python tests/workflow_e2e.py 8766 8788` 检查整包内容、回读、移动布局和自定义正文。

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

回归检查可运行 `python -m unittest tests.test_anatomy`、`node tests/acceptance.cjs` 和 `node tools/check_reader.cjs`。已启动本地或团队预览服务且装有 Playwright 和 Edge 时，运行 `python tests/research_e2e.py 8766`，将端口换成当前服务端口即可检查完整交接流程。

更新讲义或导读后，可用 `tools/build_reader.py` 重新生成离线读本，`node tools/check_lessons.cjs` 逐条检查 KaTeX 公式。

本机使用 Python 3.12。迁移时使用 requirements.lock.txt 新建环境，需要保留本地语料、模型、OCR 语言数据和有权阅读的论文缓存。Git 忽略了 .venv、app/e5 的权重、corpus/raw、corpus/text、library/output 及个人工作记录。仅复制受版本管理的代码将缺少这些文件。

~~~powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.lock.txt
& $py -X utf8 tools\fetch_encoder.py
~~~

仅在资料缺失时按需用 tools/collect_problems.py 和 tools/build_corpus.py 重新获取并提取题面，核对哈希、OCR 及附件。论文缓存恢复见[论文库说明](library/README.md)。公开源有变化时可能无法完全重建。工作台不依赖 library/tmp 中的研究临时文件。
