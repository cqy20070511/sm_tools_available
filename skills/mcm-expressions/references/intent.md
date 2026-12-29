# 容易误判的中文意图

| 口语线索 | 先分清的对象 | 可用英语与边界 |
| --- | --- | --- |
| 就是它，一直没换 | 冠军、整体次序、分数 | first in every tested scenario 只描述第一名。the ranking remained unchanged 要核对完整次序和并列规则。scores varied little 需要数值容差。 |
| 少了两成 | 终值、差值、比率 | fell to 20% 指终值。fell by 20% 是相对降幅。fell by 20 percentage points 是绝对百分点。先确认分母。 |
| 就多了一个点 | 百分点、分数、一条记录 | an increase of one percentage point 仅适用于比例刻度。分数可能是 one point，新增观测通常是 one more observation。 |
| 这俩一起动 | 共变、因果、同现 | tended to move together 表示趋势。positively correlated 要有相关定义。led to 需要因果依据。 |
| 看着没啥差 | 近似、检验失败、等效 | differed little 是描述。did not detect a statistically significant difference 需要实际检验。equivalent 需要等效界值及证据。 |
| 可以这么干 | 可行、建议、最优 | satisfies the stated constraints 需要约束核查。we recommend 要有判断标准。best among the tested options 不能自动升级为 global optimum。 |
| 它用不了 | 未取得数据、假设不成立、决策不可行 | was unavailable 描述未获得。violated the independence assumption 指明失效前提。was infeasible 表示违反了哪条硬约束。 |
| 我们拿这个估了下 | 估参数、预测未来、插补缺失 | estimated a parameter、forecast demand for the next period、imputed missing entries 分别对应不同任务。 |
| 我们验证了一下 | 检查实现、做回测、画拟合曲线 | verified the implementation against a known solution 或 evaluated forecasts on later observations 都需对应操作。仅在训练集拟合就写 fitted。 |
| 上一问算的接着用 | 输出、输入和单位 | 把具体量带入新句。We used the estimated arrival rates as inputs to the queueing model. 先确认不是把平均到达间隔误作到达率。 |
| 稍微调了几下 | 只变一个、联合变化或重新训练 | varied one parameter at a time 需要其他输入固定。refitted the model under each setting 需要实际重新拟合。 |
| 有些记录没用上 | 缺失、零值、删失、主动剔除 | missing、observed zero、right-censored、excluded 分开处理。没有观察到事件不一定表示事件不会发生。 |

## 含否定与让步的完整例子

原话为“预测总体偏低，可一到周末就不一定了”。若总体依据是平均有符号误差，则写 On average, the forecasts fell below the observed values. This pattern did not hold consistently on weekends. 如果周末从未单独验证，应改为 We have yet to assess whether the same pattern holds on weekends. 前者声称有不一致证据，后者表示暂时未知。

“不是每一组都变好了”可写 The improvement did not extend to every group. 不能写 No group improved。前一句只排除了全面改善。除非有逐组结果，不替作者增加哪些组表现更好的事实。
