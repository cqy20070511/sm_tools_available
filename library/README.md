# 美赛论文阅览室

双击 [index.html](index.html) 即可浏览。索引、检索、英文结构对比和本地 PDF 可离线使用，打开外部来源需要联网。若从其他电脑拷贝了代码但没有阅读缓存，可在项目根目录执行 `.venv\Scripts\python.exe library\build.py --fetch-authors` 恢复作者公开稿。

## 怎样拿自己的论文来对读

1. 先把赛题小问写成一行一项。每项各列输入、输出、最容易出错的假设、验证证据、指定受众和交付物。
2. 在“英文对读”里搜题号或方法，选两到三篇。比如搜 `2025C`，把 2510006、2522127、2511431 加入对读。这三篇都讨论奥运奖牌，但回应不确定性的方式可以不同。
3. 先独立阅读各摘要，在纸上写出你认为的结论和成立条件。点“页码与结构”复查支持它的数字、图表、评估与情景，再回到自己的同一小问。页码是 PDF 文件页码，可能与页眉不同。
4. 用下方表格列出差距，优先补缺失的实验证据和未回答的问题。发现范文里有更多章节或图表，不必为了凑数照加。最后查当届规则和原题交付要求。

| 草稿主张 | 证据定位 | 对照稿的做法 | 本稿仍缺什么 | 补做实验与复查人 |
|---|---|---|---|---|
| 示例：方案在需求下调后仍可行 | 本稿表 4，仅基准情景 | 除了单参数，另做联合冲击 | 成本与需求可能联动，未检验 | 用历史区间构造情景，求不可行阈值，建模手复核 |

若需要让 AI 帮忙，先附上本稿和你有权使用的参考内容，给它这段指令。

> 按赛题要求逐项审查我的草稿。为每项判断写出草稿页码、参考页码、差异及影响、改进实验、验收条件。把缺少分析、分析存在但呈现不清、仅章节叫法不同分开。优先指出会改变建议的弱点。不可根据标题或方法标签臆测正文，不得照搬原文、数据、模型参数、图表或引用。没有查到依据时写“待核实”。无需预测奖项。最后给三条今天即可执行的改稿任务，每条写清需要哪位队员提供哪些文件或数值。

## 六类题各从一处证据开始

| 题型 | 公开稿与页码 | 对读动作 |
|---|---|---|
| A | [2025 楼梯磨损，2524491](output/pdf/2025-A-2524491.pdf#page=6) · [队伍仓库](https://github.com/hy-0003/2025MCM-A-Finalist) | 从 PDF 第 6 页假设转到第 22–24 页的敏感性讨论，尝试找两组看似合理且产生近似磨损的参数。回查自己的反演能否区分它们。 |
| B | [2024 潜水器搜寻，2404311](output/pdf/2024-B-2404311.pdf#page=22) · [队伍仓库](https://github.com/JaspinXu/mcm-2024-b-submersible-search) | 从第 22 页备忘录倒推搜索资源、适用水域和失败后的行动。哪些结论换一个洋流情景后必须重算？ |
| C | [2025 奥运奖牌，2510006](output/pdf/2025-C-2510006.pdf#page=22) · [队伍仓库](https://github.com/Nahuyiur/2025-MCM-ICM-Problem-C) | 从第 22 页多个置信水平的图回看摘要。区间变宽不等于预测更准，另查是否用留出的历史届次验证过覆盖率。 |
| D | [2021 音乐网络，2107091](output/pdf/2021-D-2107091.pdf#page=25) · [队伍仓库](https://github.com/liujiyaoFDU/2021-ICM-D-Outstanding) | 从第 25 页备忘录挑一项网络结论，反查边方向、权重与归一化方式，再想一个反转边方向的对照实验。 |
| E | [2025 农业生态，2508861](output/pdf/2025-E-2508861.pdf#page=22) · [队伍仓库](https://github.com/Catcat-Lee/Outstanding-Winner-Paper-for-Problem-E-at-ICM-2025) | 对照第 22 页图 19 的参数扰动和第 25 页面向农户的建议信。建议有没有说明成本、时间尺度以及什么情况下应调整？ |
| F | [2024 野生动物贸易，2426291](output/pdf/2024-F-2426291.pdf#page=21) · [队伍仓库](https://github.com/K-PK66/MathematicalContestNModeling2426291) | 拿第 21 页客户备忘录核对第 2 页目录里的目标选择与项目设计。依次列出执行人、行动、成本、结果指标和退出条件。 |

以上为阅读练习。具体页码指向作者版本，只用于查找。读历史格式时须核对[当前 COMAP 说明](https://www.contest.comap.com/undergraduate/contests/mcm/instructions.php)，不要从老论文反推本届页数、字号或 AI 报告要求。

## 证据层级与覆盖面

本轮采集时间为北京时间 2026 年 12 月 28 日。下列数量互相重叠，不能相加。赛果条目是按年份、题号和控制号去重后的一支队伍。英文方法统计仅使用实际取得的作者公开版本。

| 数据 | 数量 | 怎样核验与使用 |
|---|---:|---|
| [官方题目目录](topics.json) | 148 | 用 [COMAP 历届矩阵](https://contest.comap.com/undergraduate/contests/matrix/index.html) 和 [Mathmodels 资源表](https://www.comap.org/?id=67&view=article) 对齐 1985–2026 年题名、入口及门户列示的 708 份学生稿、194 份点评数。逐题页通常要求会员，数量不代表已获得全文。 |
| [获奖赛果索引](catalog.json) | 713 | 读 108 份官方成绩报告，覆盖 2000–2026 年。含 629 个 Outstanding Winner、57 个 Finalist、27 个 Meritorious Winner。后两档只选公开稿、目录可查或特别获奖的部分队伍。每条 source_url 带成绩 PDF 页码。 |
| [作者团队来源](authors.json) | 46 | 按 Git 提交固定原始路径。45 份公开稿存本地个人阅读缓存，其中 9 O、27 F、9 M。另有一篇因[团队明确限制复制](https://github.com/TYF009/MCM-2025-Problem-E-Meritorious-Winner/blob/main/LICENSE)仅列索引。仓库的代码和 TeX 标记来自文件后缀，不保证依赖完整、可运行或可复现。 |
| [英文稿信号](data/features.json) | 44 | 9 O、26 F、9 M。A–F 各 5、9、12、9、5、4 份。2025-C-2514137 为中文 F 稿，未进入英文统计。 |
| [默认自动对照](compare.py) | 43 | 限 2016 年及以后的英文稿，现有样本为 2017–2026 年的 9 O、26 F、8 M。A–F 各 5、9、11、9、5、4 份。2014-C-28228 是旧制 ICM 的 M 稿，仍可手选。按题号筛选或排除本队后，实际样本会减少。 |
| [第三方文件名](data/index.json) | 480 | 与官方赛果匹配的唯一条目，其中 9 条另有作者公开稿。只保留索引和链接，未批量下载汇编。第三方方法分类若出现，按文件所在目录标注为线索，不视为已验证的方法。 |
| [辅助阅读](reading.json) | 222 | [威斯康星大学麦迪逊分校](https://people.math.wisc.edu/~spagnolie/COMAP/solns/)提供 2002–2012 年的 11 个合辑入口。[Chen-Jin-Han](https://github.com/Chen-Jin-Han/Math-Modeling) 提供 169 条历史题名与 40 条点评线索，[Zhangxzhang20](https://github.com/Zhangxzhang20/MCM-ICM2025) 提供另外 2 条点评线索。早期题名缺队号，可能重复、截断或有误，独立于赛果统计。 |

[精读导学](close_reading.md)从这 43 份英文稿中选择 A–F 每类两篇，逐图列出证据、局限和改稿练习。查找早年赛果建议使用完整编号“年份-题号-队号”，个别队号曾在不同届次重复使用。

[2025 获奖公布页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/)和[2026 获奖公布页](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2026/results/)可交叉复核。官方矩阵早年未列全队号，本站没有将 1985–1999 年的门户份数拆成虚构的个人条目。还可以读[官方备赛文章](https://www.contest.comap.com/undergraduate/contests/resources/index.html)、[COMAP 答疑](https://www.comap.org/blog/item/mcm-icm-info-session-recording-resources-faqs)和[高校教练的经验](https://people.math.wisc.edu/~spagnolie/COMAP/)。

### 交叉核对中的几个陷阱

- 一些汇编把 2012 年的论文放到 2013 目录，或把目录中所有文件都叫作 O 奖。比如 [39160 的正式赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2015/results/2015-ICM_Problem-C-Results.pdf)是获 INFORMS 奖的 Finalist。记录以成绩单为准。
- 2022 D/F 及 2023 Y/Z 的 Mathmodels 学生稿份数与 O 奖队数不完全一致。按[2022 公告](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2022/results/)和[2023 公告](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2023/results/)分开保存两个口径。还有些专业奖授给 Finalist，所以不按奖项后缀推断主奖。
- 2413552 的作者论文隐去控制号，仅以同仓库证书和官方名单配对。70545 的公开版从信件起始，无法取得首页摘要词数。部分作者版本页数和正式格式不一致。核验赛果不代表 COMAP 验真了仓库副本。
- [Jackksonns](https://github.com/Jackksonns/MCM-ICM-Outstanding-Papers)、[Zhangxzhang20](https://github.com/Zhangxzhang20/MCM-ICM2025)、[haiziyao](https://github.com/haiziyao/MCMICM)、[dick20](https://github.com/dick20/MCM-ICM) 与 [Chen-Jin-Han](https://github.com/Chen-Jin-Han/Math-Modeling) 用于文件名线索及跨目录交叉检索，不以仓库许可推断第三方论文许可。
- 官方 [FAQ](https://www.contest.comap.com/undergraduate/contests/mcm/faq.php) 说明了参赛稿的发表权。请把本地公开稿仅用于私人备赛阅读，不要打包转发。部分仓库提供的许可或权利声明随本地副本存放在 `output/notices/`，具体适用范围以原权利人为准。索引不绕过会员或文件保护。

## 如何理解比较结果

`library.compare.compare` 默认使用 2016 年起的同题号英文公开稿，输入 `ids` 可指定控制号，避免只按字母误配。题目分类会变，建议先查同一任务类型。小样本、有选择地公开的论文不能估算获奖率。读图表的任务密度、验证强度、结论与证据是否匹配，别只对比数字。

- 摘要词数取首页英文单词，去掉能识别的标题、表头和关键词。连字符、图像、版式会影响估计。编号图表按正文中行首的 Figure、Fig、Table 后的唯一编号统计，可能混入交叉引用或漏掉图形文字，零命中记缺失。
- 标题通过英文词形和版面行检测。只在目录找到时页码为空。方法词按标题、摘要或正文提及记录，不代表方法已采用或有效。页码按 PDF 实际顺序。参考文献、附录与 AI 报告的识别用于减少误匹配。PDF 总页数仍包括额外材料。
- 比较保留原始样本队号和逐项有效样本数。四分位数按排序后相邻值线性插值，缺失值不作零。优先推荐有相同方法词、能核查缺项的参考稿，并分散年份。没有匹配稿时不隐式改用跨题型样本。

```python
from library.compare import search, compare, compare_markdown
from library.features import extract_pdf

choices = search("奥运", problem="C", local_only=True)
draft = extract_pdf("自己的草稿.pdf")
result = compare(draft, "C", ids=["2510006", "2522127", "2511431"])
print(compare_markdown(result))
```

## 维护

在项目根目录执行。除 Git 外使用项目 Python 环境中的 PyMuPDF、requests、beautifulsoup4 和 lxml。默认构建只用离线数据。执行网络更新前保留当前索引备份。成绩目录和门户可能改版，增量后查看差异并人工核实。

```powershell
.venv\Scripts\python.exe library\build.py
.venv\Scripts\python.exe library\verify.py --full
.venv\Scripts\python.exe library\build.py --official --until 2026 --archives --analyze
.venv\Scripts\python.exe library\verify.py --reports --full
```

- `--official` 下载并重读 COMAP 公开报告与题目目录。2000–2003 采用各年份表格规则，2004 年起按页面坐标对齐队号、题号和奖项，折行和旋转页面也可处理。已编号年份再对读官方公告。若报告下载失败或主要数量异常，阻止发表不完整的索引。
- `--archives` 只拉取 GitHub 目录树，不检出第三方论文。第三方汇编与正式获奖名单匹配后只保留一个入口。作者稿是人工筛选、逐份核对后写入 `authors.json` 和 `focus.txt`，不会把任意 GitHub 文件导入阅读缓存。
- `--analyze` 校验 SHA-256 后重算英文稿指标。`verify.py --reports` 需要刚完成的 `--official` 下载缓存。只迁移索引未迁移作者稿时用 `verify.py --no-local`。网页模板是 `page.html`，实际入口为 `index.html`。

