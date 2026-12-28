# 2026 C｜知道谁出局，最多能反推多少投票信息？

**第 5 季第 9 周的淘汰结果允许出局选手获得 0% 到 25.21% 的观众票。** 同一出局结果可由多组票数产生。所有观众票同时乘一个正数不改变其占比，因而现有约束无法识别绝对票数。

![出局者票数占比上界与同周每人的可行范围](results.png)

[官方题面和附件](https://contest.comap.com/undergraduate/contests/mcm/contests/2026/problems/index.html) · [代码](run.py) · [逐周核对表](weeks.csv) · [逐人可行范围](bounds.csv) · [汇总](results.json) · [矢量图](results.svg)

在项目根目录执行 `.venv\Scripts\python.exe methods\studies\2026C\run.py`。每周的分数列按原题附件的评委记录求和，只有当周总分为正的选手视为参赛。`source_row_including_header` 为原 CSV 含表头行号。

## 先界定适用规则

按题面附录所述假设，研究采用百分比相加规则的第 3 至 27 季。248 个有分数的周中，50 周无明确淘汰、24 周多人淘汰。另有 13 个单淘汰周存在最终状态为退出且该周有得分的选手，为避免规则混合一并排除。剩余 **161 周、1,282 人次**。这是一项利用最终结果的回顾分析，无法当作实时预测。

令 jᵢ 表示选手 i 的评委分占比，fᵢ 表示未知的观众票占比，e 为当周出局者。在允许并列的近似规则下，需要

```text
fᵢ ≥ 0
Σᵢ fᵢ = 1
fₑ − fᵢ ≤ jᵢ − jₑ       (i ≠ e)
```

分别最小化和最大化某个 fᵢ 得到它在可行集上的边界。这里的上下限表示逻辑可能性，没有附带置信水平。各人的独立最大值通常不能同时达到。

## 用不同计算方式交叉检查

若出局者占比为 z，每名幸存者至少需 max(0, z+jₑ−jᵢ)。这些下限的总和加 z 不超过 1 时，该 z 才可行。上界位于总和恰好为 1 的位置。用标量求根找到它，再用 [SciPy 线性规划](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)重算每周出局者上下限，误差阈值 10⁻⁷。

出局者取 0 时，幸存者 i 的下限为 max(0,jₑ−jᵢ)。把其他幸存者都置于下限后，剩余量全部交给 i 即得到其上限。至少三名参赛者时，计算某人的下界也可以把余量交给另一名幸存者。第 5 季第 9 周对所有选手另作线性规划交叉核验。

## 结果怎样写才诚实

- 161 周中有 75 周，平均分配观众票就与出局结果相容。允许并列的假设会影响这个数量。
- 出局者可行上界的周中位数为 13.74%。要求出局总分至少低 0.001 后，161 周仍都存在可行解，中位上界变为 13.65%。
- 为减轻跨周合并计分的疑虑，只保留首周或此前一周已有淘汰记录的 139 个样本，上界中位数为 14.68%。这一筛法无法证明投票确实只计算当周。
- 幸存者单人范围宽度的中位数为 99.62 个百分点，显示约束非常松。图中圆点和表中 `illustration_only` 只是一种构造。取出局者上界一半，给幸存者先分最低需求，再均分余量。

把真实出局结果写入约束后再拿它验证推荐准确率，会产生循环论证。完整分析仍要加入可说明来源的跨周假设，单独检验不同排名规则、多人淘汰、评委二选一和可能的计分变更，并用独立信息核对模型。

## 英文写作示例

> Under equal weighting of judge and audience shares, the eliminated contestant in season 5, week 9 could have received anywhere from zero to 25.21% of the audience vote. This range describes feasible allocations. The elimination result alone gives no information about the total number of votes cast.
