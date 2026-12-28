---
name: mcm-figures
description: 在美赛项目中把已有 CSV 或模型输出转换为可复现的科研图，设计流程图、概念插图提示词及英文图注，复核现有图表的证据与版式。适用于 MCM/ICM 备赛、模拟赛和论文修订。
---

优先在项目根目录工作。完整工具位于 `figures/`，含 `catalog.json`、`render_chart` 和离线画廊。找不到此目录时，沿用当前项目绘图库和下述证据规则，不假定存在任何特定模型接口。

## 从证据到图

1. 先对照题目、模型输出和将放图的段落，写出这幅图要支持的判断。列出来源、观测单位、分母、时间窗、样本划分与缺失值。数据未提供时，只交字段清单、可执行空模板或明确标为演示的示意方案。
2. 查 `figures/cases.json` 中与题号相符的建议。按当前研究问题从 `figures/catalog.json` 的 charts 取字段及限制，从 styles 取配色。输入按实际表头映射，禁止沿用画廊里的数字或结论代替团队结果。
3. 定量图必须由数据和代码生成。流程图先建立节点与有向边列表，标清哪些边是数据依赖、条件或反馈。无环小图可用 flow。涉及回路时保留可编辑 Mermaid 或 Graphviz 源码。概念底图只表达结构，文字、数值、比例和方向由可核对的矢量层单独添加。需要提示词时见 [按任务选用](references/prompts.md)。
4. 优先用项目环境执行 `python -m figures --chart <id> --describe` 检查字段，再用 `python -m figures <csv> --chart <id> --style <style> --map <角色=列名> --paper --out <结果目录> --stem <未占用文件名>`。具体键、样例和 API 见 `figures/guide.md`。若题意需要加权、删失处理、外部空间投影等模板未覆盖的功能，按合理方法另写脚本并保留依据。
5. 用 `python -m figures.audit <图.json> --csv <输入.csv> --width-mm <版面内实宽>` 复核。独立重算与结论相关的代表值，核对分组、轴、区间、缺失、异常和单位。查看 PNG 和最终 PDF，确保缩放后文字可读，颜色有第二种编码。没有实际检查的项目标为待核。

## 给队友的交付

给出图片与脚本路径、可重跑命令、英文图注和一句中文判断。图注解释数据口径、标记含义、统计区间和关键限制。标明实测、历史回测、情景模拟或概念示意。遇到半成品保留原文件并指出变更位置。正式提交前按当届 [COMAP 要求](https://contest.comap.com/undergraduate/contests/mcm/instructions.php) 及 [AI 政策示例](https://www.contest.comap.com/undergraduate/contests/mcm/flyer/Contest_AI_Policy.pdf) 保留工具、用途、实际输入输出、核验和引用信息。避免编造工具版本、采集来源或核验过程。
