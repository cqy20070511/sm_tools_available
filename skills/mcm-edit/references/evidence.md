# 当证据限制句子的力度

## 找到比较基准

- 画一条有方向的箭头，从参照组到新方案。把指标写在箭头旁，标清越大还是越好。对下降型损失，用参照损失减新损失表示改善量；若写“变化”，先说明差值定义。
- 从 20% 到 15%，终值为 15%，下降 5 个百分点，相对降幅为 25%。三种口径分别写作 fell **to** 15%、fell **by** 5 percentage points、fell **by** 25% relative to the baseline。额外换算只在用户需要、基准非零且两端同口径时使用，单列算式。若基准为负，先报告绝对变化并澄清分母。
- A had a lower MAE than B (2.1 vs. 2.4 days). 检查括号中的首值对应主语。A exceeded B by 2 units 不等于 A was twice as high as B。多项并列时逐一检查 respectively 的次序，超过两对通常改表。
- 检查平均数如何加权。例中每场有不同数量的球，每场等权的平均 Brier 分数与所有球混合后的 Brier 分数不同。写明 averaged over matches 或 pooled across points。误差项是百分数、均方、均方根还是带符号差都要另查。

## 证据与谓语必须匹配

| 手上的证据 | 可以写 | 还不能宣布 |
| --- | --- | --- |
| 一次留出误差较低 | had a lower error on the held-out set | consistently outperformed, significantly improved |
| 已定义统计量的区间跨零 | the interval for the difference included zero | no effect, equivalent |
| 两组观察记录相关 | was associated with, was correlated with | caused, prevented |
| 规则变化后的模型情景 | under this scenario, the model projected… | 实施后的实际收益 |
| 在一批权重下第一名相同 | ranked first across the tested settings | 全部排名、分数和机制都稳健 |
| 有限次启发式搜索 | the best feasible solution found in these runs | the global optimum |
| 独立求得的可行成本与下界相等 | attained the lower bound under the stated constraints | 放宽约束后也最优 |

原稿已据实报告显著性时保留统计量、方向、检验设计、阈值与多重比较口径。只有“明显”二字时不补 statistically。观察到的效果幅度、统计证据与实际可用性分三层写。若行动门槛为 10 分钟，预计节省 4 分钟且估计精确，也不能写成已满足行动条件。

## 置信区间和预测区间

看区间覆盖的对象。系数的置信区间描述估计程序的不确定性，未来个体的预测区间还包括个体波动。模型给出的后验区间需要保留先验与模型条件。避免将方法不同的三个 interval 改成同一个词。不要凭两个独立区间的重叠给差值做检验。

## 因果方向和限定范围

We found no evidence that X increased Y 保留方向限定。We found no association 把“未观察到增加”扩大到了所有方向。注意 only、except、unless、no less than、at most、before、after、without 的作用域。特别核对文字与数学不等号在边界相等时是否一致。

标题中删除 estimated、simulated 或 projected 可能把模型产物写成观测。摘要压缩时先删重复性描述，保留区别训练集与测试集、地域边界和时间跨度的短语。

## 从警报回到原句

`check_edit.py` 将引用、数字单位、公式、术语和图表指向视作带重复次数的清单。新增、缺失或顺序变化意味着回查语境。方向和语气词属于提示，语法替换可触发误报。脚本不能理解跨句指代、图内标签、隐式单位、嵌套 TeX 或等价推理。人工给每个关键句写出主语、比较对象、指标与范围，原句和改稿各做一次。
