# 让自己的 Agent 直接使用美赛工作台

在已经接入的项目里开一个新对话，把目标和材料交给自己的 Agent 即可。可以先复制这句话试用，整个过程只用工作台自带的练习稿。

> 用美赛工作台的 MCP 找到论文比对 Skill，读完说明和需要的参考文件，用练习稿跑一次比对。指出原文哪里把相关性写成因果，检查修订后是否还存在，给出一条能放进英文论文的建议。列出证据所在行，不需要打包。

客户端会在本机按需启动 `mcp_server.py`，通过标准输入输出（stdio）通讯。服务使用 [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/fastmcp/)。无需打开网页、启动 HTTP 服务、设置端口或另配模型密钥。阅读、决策、写作和交付由你选择的 Agent 完成。工作台提供可检索的资料、脚本和可复核的计算结果。

## 从纯静态网页交接任务

网页无需连接本机即可选取资源。在「任务组装器」写下目标、勾选关注点并补充要求，点 **复制 MCP 任务**。把这段指令粘贴给已接入的 Agent，它会按资源编号读取匹配的 Skill、配套文件及公开资料。没有连接 MCP 的队友仍可导出 ZIP。

指令会包含手写笔记、自定义 Skill 正文、验收记录和附件名称，请先核对内容。浏览器不会自动传送源文件。需要分析稿件时，请在 Agent 里指定对应文件。若 Agent 找不到新加入的资料，请先更新本机工作台，再重启 Agent。网站地址只用于浏览，无法用作 MCP 服务地址。

## 首次接入或换电脑

1. 在本机保存完整工作台目录。建议使用 Python 3.11 或 3.12 和项目的虚拟环境。以下是 Windows PowerShell 命令，已有 `.venv` 时跳过第一行。如果还要运行网页，按 [README](../README.md) 安装网页依赖。

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt
```

2. 在本机工作台的「Skill 中心 → 接入 MCP」复制所需配置。静态网页版在同一位置提供本地安装和生成配置的命令。也可以在终端运行下面的一条命令获取同样的绝对路径。其他系统把 Python 改为 `.venv/bin/python`。这些命令只打印配置，不会修改客户端。

```powershell
.venv\Scripts\python.exe -X utf8 mcp_server.py --config toml
.venv\Scripts\python.exe -X utf8 mcp_server.py --config json
```

3. 将 `mcm_workbench` 这一项合并到实际做题的项目，保留原有设置。配置里的两个路径指向安装工作台的位置。比赛项目可以在另一个文件夹。

- **Codex** 使用 TOML，放入受信任项目的 `.codex/config.toml`。如需所有项目可用，可合并到用户配置。参见 [Codex 的 MCP 接入](https://developers.openai.com/codex/mcp/) 和 [项目配置范围](https://developers.openai.com/codex/config-basic/)。
- **Claude Code** 支持 JSON 项目配置 `.mcp.json`。只想在当前项目自己使用时，可在 PowerShell 里从工作台目录运行下面的命令，注册到本机项目范围。已注册的客户端可跳过。参见 [Claude Code 的 MCP 配置范围](https://code.claude.com/docs/en/mcp)。

```powershell
$pythonPath = (Resolve-Path .venv\Scripts\python.exe).Path
$entry = (Resolve-Path mcp_server.py).Path
claude mcp add --scope local --transport stdio mcm_workbench -- $pythonPath -B -X utf8 $entry
```

- **其他本机 Agent** 使用支持 stdio 的客户端。可以合并 JSON 的 `mcpServers`，或把 `command` 和 `args` 分别填入程序和参数栏。不要把本机网页地址填进远程 MCP 地址栏。只支持远程 HTTP 的 Agent 无法连接这套本机服务。

4. 从配置所在项目重新打开客户端或新建会话。可在对应项目运行 `codex mcp get mcm_workbench` 或 `claude mcp get mcm_workbench`。在对话里让 Agent 调用 `mcm_overview` 查询实际安装数量。可选运行 `.venv\Scripts\python.exe -B -X utf8 -m unittest tests.test_mcp_server`，该测试会真正连接服务、核对整套 Skill，再清理本次测试目录。

## 怎样交代任务

**选模型与回测**

> 我有三年逐日客流量，要预测未来七天。查找适合的时间序列 Skill，读讲义并按需准备本机目录。先说明怎样划分滚动验证窗口，如何确保节假日和天气变量在预测当天可知。数据不足就列出缺项。

**按样图做图**

> 从科研绘图里找两种不同构图的收敛曲线，读取外观说明并直接看图。用我提供的日志作图，保留原来的算法名与优化方向。没有重复试验就不要画不确定性带。给我可修改的绘图代码。

**审稿与验收**

> 对我的摘要做英文润色，再对照原稿核对数字、方向和术语。随后检查交给你的 PDF 并复算测试集 CSV 的 RMSE。把能确认的错误、证据和还需要判断的地方分开列出。

Agent 可以直接传正文或 CSV 文本。如果要读已交给 Agent 的 PDF、Word 或 CSV，可让具备本机文件权限的 Agent 把指定文件复制到 `mcm_overview` 给出的 `inputs` 目录，再用文件名调用。服务拒绝目录跳转、任意绝对路径和指向其他位置的链接。稿件限 32 MiB，直接传入的正文限 25 万字符。

## 13 个工具

| 工具 | 典型用法 |
| --- | --- |
| `mcm_overview` | 列出本机可用类别、Skill 来源和输入目录。|
| `mcm_search` | 按中文意图、标题、编号和 Skill 正文检索。`kind=skill` 时可选 `origin=workbench` 或 `github`。空查询可分页列出全部。|
| `mcm_inspect` | 查看指定条目的来源、入口、文件、版本与原件标记。|
| `mcm_use_skill` | 用 `mcm-review`、`skill:statsmodels` 或 `fig:convergence~lagoon` 等读取指令。由 Agent 应用到当前问题。|
| `mcm_read` | 读取指定文件，例如 `method:regression` 的 `原理.md`、`讲义.md` 或某个 Skill 的 `references/…`。二进制文件可用 `binary=true`。|
| `mcm_image` | 将参考图直接返回给支持图片的客户端。大于 5 MiB 的图片用 `mcm_prepare`。|
| `mcm_pdf_page` | 读取已登记 PDF 的文字层，物理页从 1 开始。扫描页和公式需要回看原件。|
| `mcm_prepare` | 将多个条目按给定顺序写入新任务目录，保留共享依赖。返回绝对路径，最多 80 项、400 MiB。|
| `mcm_expressions` | 用中文找英文句式、术语、方法段或搭配。`mode` 可选 `frame`、`term`、`method`、`usage`，请用自己的事实替换槽位。|
| `mcm_review` | 比对正文、题目要求、修订稿和同类写法。可传最多四份对照材料。默认给差异底稿，`full=true` 返回全部依据。|
| `mcm_edit_check` | 检查英文原文与修改稿的数值、方向、公式、引用及指定术语是否发生变化。|
| `mcm_layout` | 检查 PDF 页数、页眉、字号等。AI 附报首页只在已确认后传入 `ai_start`。当届规则须另行核对。|
| `mcm_verify` | 支持预测指标、分类、约束、TOPSIS、马尔可夫和历史最优序列复算。字段见 `mcm-acceptance` 的 `references/tables.md`。|

检索支持 `skill`、`method`、`type`、`case`、`paper`、`reading`、`other`、`figure`、`winner`、`doc`、`url` 和 `phrase`。`next_offset` 有值时，保持其他参数不变，用它作为下次的 `offset`。只需要指令时直接读取即可。支持 MCP 资源和提示词的客户端还可使用 `mcm://workbench/catalog`、`mcm://workbench/skills/mcm-review` 和 `mcm_task`。

例如，Agent 可直接把下面的参数传给 `mcm_prepare`，从返回的 `instructions` 开始工作。

```json
{
  "ids": ["mcm-modeling", "method:regression", "mcm-review", "mcm-edit"],
  "goal": "按本队的数据口径解释回归模型，复核方法段，再润色英文并核对数字。"
}
```

## 哪些内容会被读取和保存

- 工作台提供已发布的 14 套内置和 49 套 GitHub Skill、绘图外观 Skill 和登记资料。浏览器中尚未发布的编辑、个人任务草稿和历史上传文件不会自动同步。外部资料有些只有出处与索引，服务不会自行下载。
- 本机安装了论文、获奖插图、题面及原始附件时，先查看文件清单。默认只交付说明和索引。明确选定并获准使用原件后，Agent 才应对相应条目传 `include_originals=true`。这是工具参数，并非独立的人工授权弹窗。批量准备时该参数作用于本次全部条目。工作台不主动上传材料，接入云模型的客户端可能把工具结果发给模型。
- `.mcp-local/inputs/` 存放指定输入，`.mcp-local/packs/` 内每次生成独立目录，含 `AGENTS.md`、`manifest.json` 和所选资料。复核脚本的临时目录会自动清理。输入和任务目录保留在本机，使用完后可自行清理。请勿把本机配置、稿件、受限资料及任务目录提交到共享仓库。
- 直接运行仅限工作台内置的五类脚本。服务不接受任意命令，不自动执行第三方脚本。第三方资料可能需要另装依赖，应先审查内容、来源和许可。索引、关键词匹配与脚本提示都需要结合实际任务复查。
- 升级工作台或移动目录后重启客户端，必要时重新生成配置。网页显示「暂时无法生成本机配置」时可以使用终端命令获取配置。停用时删除对应配置项，Claude Code 的本机项目注册也可用 `claude mcp remove mcm_workbench -s local` 移除。
