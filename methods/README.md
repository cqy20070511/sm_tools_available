# 美赛建模工具｜从题面到验证

[45 种方法与代码](guide.md) · [40 张扩展讲解](extended.md) · [四题真实数据演练](studies/README.md) · [教材与 GitHub 选择](sources.md) · [项目选模技能](mcm-modeling/SKILL.md)

共 85 张卡。45 张核心卡带可运行模板，40 张扩展卡详细说明特定算法、常见变体和替代方法。两者会有主题重叠。例如核心卡 `tree` 实现回归随机森林，扩展卡 `random_forest` 进一步讲解树间相关和适用边界。机器可读入口为 [catalog.json](catalog.json) 与 [extended.json](extended.json)。

## 先做一次 5 分钟练习

从项目根目录打开 PowerShell。项目已有虚拟环境，执行下面命令无需联网。

```powershell
.venv\Scripts\python.exe methods\run.py --list
.venv\Scripts\python.exe methods\run.py --find 聚类
.venv\Scripts\python.exe methods\run.py xgboost --describe
.venv\Scripts\python.exe methods\run.py ode --describe
.venv\Scripts\python.exe methods\run.py ode
.venv\Scripts\python.exe methods\run.py regression --input methods\examples\regression_csv.json
```

1. `--list` 列出方法、题型及是否可运行。`--find` 搜索中英文关键词。`--describe` 显示原理、假设、检验办法、英文句式与已有函数参数。
2. `ode` 用**合成教学数据**模拟放电。初始能量 24 Wh、功率 3 W、附加损耗率 0.04/h，降至 2 Wh 约需 6.28 h。把损耗率改为零，应得到 (24−2)/3≈7.33 h，这是可手算的程序核验。
3. 最后一条用[示例 CSV](examples/energy.csv)里的 8 条训练记录拟合功率、时长和能耗的简单关系，在后 4 条上 MAE 约 0.265 Wh。仅用于练习字段映射。若研究真实耗电，输入功率乘以时长才是合理的起始机制，还需与更好的基线比较。

## 复用到自己的数据

**方法一，修改 JSON 参数。** 以下命令会把例子导出到自选工作文件。用编辑器将其中数字替换为真实参数后，执行第二条。输出路径已存在时工具会保留原内容，显式加 `--force` 可替换。

```powershell
.venv\Scripts\python.exe methods\run.py ode --example -o work\battery.json
.venv\Scripts\python.exe methods\run.py ode --input work\battery.json -o work\battery_result.json
```

输出记录方法、展开 CSV 与函数默认参数后的 SHA-256、相关库版本、种子和验证提示。含有随机步骤的模板会记录有效种子，确定性模板该字段为空。代码或软件环境变化时仍需重新核验。

**方法二，将 CSV 列映射到命名参数。** 参考[完整配置](examples/regression_csv.json)。以下取 CSV 中 split 字段等于 train 的两列数值，产生二维矩阵。

```json
{
  "$csv": "energy.csv",
  "columns": ["load_w", "hours"],
  "where": {"split": "train"}
}
```

- CSV 路径相对于参数文件，使用 UTF-8 或带 BOM 的 UTF-8。第一行必须是唯一列名。
- `column` 只取一列并产生一维数组。`columns` 即使只有一个列名也保留二维形状。
- `where` 先做原文本等值筛选，多条件需同时成立。`start` 与 `stop` 随后按从零开始、左闭右开的行区间切片。工具保持原文件顺序，不自动按时间排序。
- 数值空缺、无穷和乱码触发错误。组名或带前导零的 ID 可用 `"text": true`。请先处理缺失机制与单位，不要直接填零。
- 同一份训练特征、目标和组名必须使用相同的行筛选。外部表合并前先核对唯一键，评估集不能参与编码和调参。

**方法三，从自己的 Python 代码调用。**

```python
from methods import example, run

params = example("ode")
constant = run("ode", {**params, "k": 0})
with_loss = run("ode", params)
print(constant["hit_time"], with_loss["hit_time"])

# 让本地敏感性模板计算自定义函数的单因素响应
def cost(x):
    return x[0] * x[1] + 20 / x[1]

analysis = run("sensitivity", dict(
    base=[4, 2], lower=[3, 1], upper=[6, 4], function=cost, threshold=20
))
print(analysis["effects"])
```

`run("id")` 会运行相应的[合成示例](examples/inputs.json)。`run("id", params)` 要求参数完整，不会自动补入教学数据。多数模板使用从 0 开始的行号或节点编号。命令行不执行字符串表达式，自定义目标函数请直接修改 Python。

## 怎样选到合适的方法

| 题目真正要求 | 先算的参照值 | 候选方法 | 首先验证 |
|---|---|---|---|
| 什么时候达到某阈值 | 常率解析解 | ode、inverse、state_space | 单位、边界、初值、可辨识参数 |
| 在资源限制下安排多少件 | 手工构造的可行表 | lp、milp、dynamic_programming | 每条容量限制和整数约束 |
| 不同人群的发生概率或次数 | 训练期发生率 | logistic、glm、mixed_effects | 暴露量、分组、校准和缺失 |
| 预测下一期或下一届 | 上期值或同季值 | time_series、grey、tree | 时点泄漏、滚动验证、未入选对象 |
| 路网中断后如何补救 | 原路和原始运力 | shortest_path、flow、network、route | 单行、断连、容量和未服务人口 |
| 政策前后发生了什么 | 同期未实施组变化 | causal、bootstrap、game_theory | 干预前趋势、同期冲击、行为反应 |
| 哪个方案值得推荐 | 等权与最低成本 | multiobjective、topsis、robust | 不可补偿的底线、权重变化和极端情景 |
| 隐藏变量能否唯一恢复 | 先求边界 | inverse、lp、bayesian | 不同隐藏值能否生成相同观测 |

各方法的**适用范围与真实实现**请参阅[手册](guide.md)。例如 `nonlinear` 演示带线性约束的二次目标，`pde` 演示一维热传导，`route` 是容量约束下的可行构造，`mixed_effects` 是随机截距，`causal` 是共同实施时点的两期比较。遇到不同机制、时序或约束时，需要替换对应模型并重新验证。

## 发给建模助手的任务

以下文本可直接与题面、数据字典和实测结果一起使用。若调用项目内的技能，指定 [mcm-modeling/SKILL.md](mcm-modeling/SKILL.md) 路径。本项目没有改动全局技能目录。

> 读取当前题面、字段字典与 methods/guide.md。按子任务列出受众、可控量、目标、数据使用边界和交付物。先给一份可手算或可回放的基线，说明最可能失败的地方。只选能弥补该缺陷的方法，给出数学式、参数来源、单位、复杂度与拒用条件。将真实字段逐项映射到本地函数。冻结验证对象与时点后再运行，另用独立计算核对结果。输出一张样本外或情景对照表，并指出结论在哪些条件下会翻转。把没有证据的陈述标成待验证，最后附一段不夸大结论的英文解释。

## 核验和维护

```powershell
.venv\Scripts\python.exe -W error -m unittest methods.test_models
.venv\Scripts\python.exe -W error methods\studies\check.py
.venv\Scripts\python.exe methods\guide.py
```

第一条覆盖全部 45 个示例、解析解或数学性质、异常保护和命令行读写。第二条独立核验四项历史数据练习的原文件摘要和核心指标。第三条在修改方法卡、题型或 Python 函数后重新生成手册。[24 道原创未见题](benchmarks.json)用于评估推荐效果，每题给出多种合理候选，不能当作唯一正确答案。若将它们用于训练或规则调优，下一轮应另备独立测试题。

所有模板都用于学习和复核。赛时以具体题面和[当届官方要求](https://contest.comap.com/undergraduate/contests/mcm/instructions.html)为准，记录引用、工具使用和团队自行验证的过程。
