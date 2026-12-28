# 四道真实赛题实验

先读每题复现报告里的数据使用边界，再启动脚本。四个例子各聚焦一个可核验的问题，保留了输入文件的 SHA-256、关键参数或种子、依赖版本、结果表及可编辑 SVG。它们是备赛训练材料，尚未涵盖每道原题的全部交付项。

| 练习 | 适合训练 | 核验重点 |
|---|---|---|
| [2023 Y 二手帆船](2023Y/README.md) | 新船型泛化、地区匹配、区间 | 船型之间无训练测试交叉，比较挂牌等权与船型等权 |
| [2024 C 温网](2024C/README.md) | 按轮次验证、信息时点、随机化检验 | 发球方可知，当前分结果不可用 |
| [2025 C 奖牌榜](2025C/README.md) | 滚动预测、范围核验、候选总体 | 追踪每届候选外遗漏的奖牌数 |
| [2026 C 观众投票](2026C/README.md) | 逆问题、线性约束、可辨识性 | 两种独立方式重算边界，区别可能范围与概率区间 |

以下命令从项目根目录启动，只读取项目内的历史数据，写回各练习目录中的机器结果、图和表。改代码实验前可先保留自定义输出副本。

```powershell
.venv\Scripts\python.exe methods\studies\2023Y\run.py
.venv\Scripts\python.exe methods\studies\2024C\run.py
.venv\Scripts\python.exe methods\studies\2025C\run.py
.venv\Scripts\python.exe methods\studies\2026C\run.py
.venv\Scripts\python.exe methods\studies\check.py
```

每次复盘写下三件事。最简单基线在哪里失败，增加哪一个变量改变了结论，哪一种样本外证据仍然缺少。表述与代码应当对应真实执行结果，参赛时按当届政策记录使用的工具。
