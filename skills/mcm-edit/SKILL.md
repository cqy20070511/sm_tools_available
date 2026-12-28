---
name: mcm-edit
description: 对美赛英文摘要、方法、结果、讨论、局限或备忘录做忠实润色。通过本地 Python 包生成改写候选、证据差异与 AI 使用记录，适合逐段改写、去套话和核查数值引文是否保持原意。
---

# 美赛英文润色与证据复核

从包含 app、writing 和 .venv 的美赛项目根目录运行。保持原有论证、数据与披露。目标是使英文读者清楚是谁在什么条件下做了什么。不要根据检测器分数调整风格，也不要把真实的 AI 使用改写成未使用。

## 取得候选与证据差异

下例可直接在 PowerShell 试跑。无参数时仅使用虚构句子做本地规则改写。处理真实稿件时，在命令最后的短横线后追加 UTF-8 文本路径、段落类型和可选的本地模型名。例如 "draft.txt" Results。每次处理含 10 至 7000 个字符的一个段落，保留 LaTeX 和引文。段落类型支持 Summary、Introduction、Methods、Results、Discussion、Limitations 和 Memo。

~~~powershell
@'
import json, sys
from datetime import datetime
from pathlib import Path
from app.assistant import revise, difference, ai_report
from writing.review import repair

args = sys.argv[1:]
text = Path(args[0]).read_text(encoding="utf-8-sig") if args else (
    "It is worth noting that we utilized 37 samples in order to assess costs [4].")
section = args[1] if len(args)>1 else "Results"
model = args[2] if len(args)>2 else ""
result = revise(text, section=section, model=model)
candidate = result["revised"] if model else repair(text)
result["candidate"] = candidate
result["checks"] = difference(text, candidate) if candidate else None
out = Path("output") / "edit" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
out.mkdir(parents=True)
(out/"audit.json").write_text(json.dumps(result, ensure_ascii=False, indent=2,
                                       allow_nan=False), encoding="utf-8")
if candidate:
    filename = "needs-review.txt" if any(result["checks"].values()) else "candidate.txt"
    (out/filename).write_text(candidate, encoding="utf-8")
if result.get("log"):
    log = dict(result["log"], purpose=f"Editing the {section} passage")
    (out/"ai-record.md").write_text(ai_report([log]), encoding="utf-8")
print(out.resolve(), result["checks"])
'@ | .\.venv\Scripts\python.exe -B -X utf8 -
~~~

默认不调用模型。需要本地模型时先运行下面的命令，选择实际存在、符合用户意图的名称作为第三个参数。模型不可用时保留离线分析，依据原文和 audit.json 中的 findings 直接撰写候选。无模型时 repair 只处理有限的表达，空字符串表示没有规则替换。输出目录中的原始证据、提示词和模型记录应留在本地。

~~~powershell
.\.venv\Scripts\python.exe -B -X utf8 -c "from app.ai import models; print(models())"
~~~

## 审核后再交付

- 对每个改写版本运行 app.assistant.difference(原文, 改写)。逐项追查 missing 和 added，包括正负号、小数、百分号、样本量、区间端点、公式与文献编号。检测到差异的候选单独命名为 needs-review.txt。例如模型省去 [4] 时，先回看原句和引用对象，恢复到相应论断处后重跑检查。不能将未确认的版本视为可提交稿。
- 空差异只说明提取到的标记数量一致。人工逐句检查单位、方法名、数据分组、时序、比较双方、否定词和限定词。即使数值都保留，把 A 优于 B 改成 B 优于 A 仍属错误。
- 摘要优先交代决策和核心结果，方法说明假设与计算操作，结果说明同口径基线、单位和误差，讨论标出适用条件，备忘录写清受众、行动与触发条件。保留原作者的术语和语气。未经验证的因果、显著性和外推结论单独指出。
- 返回英文候选、简短中文修改理由和待核实证据。缺数字或文献时向用户说明哪一项需要补证，避免擅填。保留原稿，按用户要求交付独立修订稿或差异。
- 使用了 AI 时检查实际模型、版本、输入、输出及采纳情况。ai-record.md 仅覆盖本次本地模型调用。其他实质性 AI 协助也应据实记录，并完成文内引用、参考文献与使用报告。参见[项目英文写作指南](../../writing/english.md)和[提交核验清单](../../writing/format.md)。
