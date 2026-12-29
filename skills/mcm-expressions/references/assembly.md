# 从几个中文意图组装成一段英文

## 选择信息焦点

- 前文在说研究对象，把它放到下一句主语。前文在比较不同处理动作，用 We 加具体动词说明选择。先说明目的时，to 短语与主句动作应有同一执行者。
- 第一次出现的方法写出全称，之后沿用用户的简称。注意 a Bayesian model、an ARIMA model 的发音。限制条件、单位和量纲不能因压缩而消失。
- 先区分并列、转折、时间先后和因果。两件事先后发生可以写 then，若没有推断依据，不要把 then 换成 therefore。可用 This estimate 衔接已经说清的估计量，多个估计同时出现时重写量名。

## 三句的组装演练

中文素材为“为了不看未来，按年份切。只在早些年份定参数。之后拿最近一期的数作基准，看看在后面哪些年更准。”用户没有给出改善方向。

| 意图 | 建议主干 | 证据要求 |
| --- | --- | --- |
| 为什么划分 | To keep future observations out of model fitting, we split the records by year. | 时间顺序真实，不能混用未来特征 |
| 在哪拟合 | We estimated the parameters using earlier years alone. | 拟合和调参实际使用范围 |
| 怎么比较 | For each later year, we compared the forecast error with that of a baseline that repeated the most recent observation. | 误差指标、各期可见信息及基准定义 |

若前两句来自同一操作，可合并为 We split the records by year and estimated the parameters using only earlier observations. For each subsequent year, we compared the model’s forecast error with that of a baseline that carried the latest available value forward.

回译时应能恢复三点，按年划分、只用过去估计、逐年与沿用上期值的基准比较。不能增加误差降低、每年重新拟合或独立外部验证。用户若未说明误差类型，可以使用 forecast error，不能添加 RMSE。

## 交付前逐项核对

1. 数值、负号、小数位、上下限、比较方向和顺序分别对齐。区间是系数、均值、未来个体还是情景范围。
2. 用训练期估得的结论是否被写成未来表现。预测和模拟是否被写成实测。最优是否有严格求解依据。
3. 术语记录中同一概念应保留同一英文核心词。逐项检查冠词、代词、名词单复数、缩写、主谓一致和时态。
4. 引用与公式标记保持对应，不自动生成文献键。标明候选需要额外条件的地方。模板中的方括号槽位不能直接进入终稿。
