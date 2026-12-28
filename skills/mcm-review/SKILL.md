---
name: mcm-review
description: 在本地美赛工作台比较 MCM/ICM 草稿与已索引参考论文，定位结构、逐问覆盖、英文论证和证据差距，生成可逐项验收的修订清单。适合整稿复核、定向对照及改前改后复查。
---

# 美赛文稿对照

从包含 writing、library 和 .venv 的美赛项目根目录运行。默认只读用户稿件和本地样稿。先区分用户想检验的题面、内容证据和排版。仅需改写某个英文段落时，直接按该段实际证据编辑。

## 获取可核验的差异

以下 PowerShell 示例读取项目自带的虚构练习稿，生成独立的 Markdown 和 JSON。实际运行时，将末行两个参数换为用户稿路径和题号。若既有稿件属于历史真题，可追加实际题号如 2024D 以启用逐问比对。虚构练习稿不应绑定真实题面。

~~~powershell
@'
import json, sys
from datetime import datetime
from pathlib import Path
from writing.review import review, report

src, letter, *case = sys.argv[1:]
data = review(path=Path(src), problem=letter.upper(),
              question=case[0].upper() if case else "")
out = Path("output") / "review" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
out.mkdir(parents=True)
(out/"review.md").write_text(report(data), encoding="utf-8")
(out/"review.json").write_text(json.dumps(data, ensure_ascii=False, indent=2,
                                       allow_nan=False), encoding="utf-8")
print(out.resolve(), data["summary"])
'@ | .\.venv\Scripts\python.exe -B -X utf8 - "writing/demo.pdf" D
~~~

- 粘贴稿用 review(text=原文, problem=题号)。TeX 片段可附 filename="draft.tex"。只有 PDF 才能给出物理页码。扫描或图像页先核对文本层，无法定位时如实标记。
- 指定样稿时，把项目已有的论文 ID 列表传给 ids。可先从返回的 comparison.sample_ids 确认候选。核对 summary.n、实际题型、年份与样本范围。改前改后尽量使用同组样稿。若样本为零，仍可分析原稿证据，不报虚构的同类占比。
- 需要版式检查时，另用 writing.layout.inspect(path=稿件, folder=预览目录, problem=题号, used_ai="unknown")，再用 writing.layout.report 生成单独报告。不要把人为设置的版面阈值当作比赛规则。[提交核验清单](../../writing/format.md)列出边界。

## 把自动提示变成可执行的修订清单

1. 按 notes 的优先级回到草稿原句。先看任务漏答、基线不公平、结论无数值和验证失当。已合并到其他段落的内容可以用交叉引用解决。只收到片段时，限定判断范围。
2. 每项写明原句所在页或句段、缺口、建议动作、需要补算的量和验收条件。coverage 的题面编号用于回看原题，匹配分数只帮助找候选句。核对题面要求的对象、时点、单位和交付物是否在正文真的出现。
3. 有参考定位时，按 reference.path 打开本地 PDF 第 reference.page 个物理页，搜索 reference.locator 并阅读上下文。说明这段如何组织证据，例如先述比较口径再给误差及失败条件。引用样稿 ID、页码和检索词即可。避免搬用原句、模型设定或对方数据。
4. 检查 signals 的样本句是否来自页眉、页脚、图注、参考文献或 AI 记录。不能把命中次数等同论证质量。示范句中的方括号只有取得真实证据才能替换。新数值须指回原始图表或计算记录。
5. 交付报告路径、最关键的修改建议和未能核实的地方。若用户给出修订稿，重复运行并逐项核对旧问题是否得到证据支持，说明仍存的限制。
