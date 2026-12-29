# 按段落职责重写

## 编辑路线

1. 先定位段落回答的问题。若改写后读者找不到“为什么这样建模”，优先补回输入、限制与决策之间的联系；原稿缺依据时给出具体追问。
2. 每句只承担一个主要判断。重复主语时可以合并，方法与结果跨多个限定时分开，避免 linking words 替代逻辑。明确图表中的证据属于该句的哪个从句。
3. 对照前后两段。输出到输入的承接写成 We used the estimated arrival rates to size the service team. 只有前段确实估计了到达率、后段确实据此配置人手才这样写。
4. 术语优先沿用作者的符号表。forecast 用于未来值，estimate 可描述当前未知量或参数，fit 表示利用数据确定模型参数，validate 要说明留出或外部验证依据，verify a calculation 要交代独立复核方式。

## 段落选择

| 场景 | 推荐组织 | 交付前追问 |
| --- | --- | --- |
| 摘要 | 任务和决策 → 最关键的方法选择 → 同口径结果 → 建议与边界 | 每个必答项的答案能否定位，范围与正文是否一致 |
| 引言 | 具体矛盾 → 可观察量 → 需回答的问题 | 背景判断是否有来源，是否提前许诺无依据的发现 |
| 假设 | 未观测因素 → 简化依据 → 可能改变的输出 | 条件在后文哪里被实际使用 |
| 方法 | 输入与单位 → 选择原因 → 操作 → 输出 | 谁拟合了什么，训练数据来自何时，验证集是否独立 |
| 结果 | 指标和方向 → 数值与基准 → 限定范围 | 是数值更优、统计显著还是足以行动 |
| 讨论与局限 | 机制假说 → 替代解释 → 受影响结论 → 可行复核 | 删掉套话后能否说出失效在哪个情景 |
| 图注 | 对象 → 横纵轴或面板 → 单位与区间含义 | 阴影表示预测范围、标准差还是置信区间 |
| 备忘录 | 指定受众 → 建议与成本 → 触发界限 → 何时更新 | 有限资源下谁能真正实施，什么条件下要撤回 |

描述已做的拟合和测试通常用过去时。图表当前呈现、定义和一般性质通常用现在时。模型情景可用 would、projected 或 under… 交代条件。全文时态允许随功能变化。

## 迁移练习

**方法**　Based on the observed flows, the parameters were estimated by using an optimization method.

若记录表明目标是最小化流量残差平方和，可写 We estimated the parameters by minimizing the sum of squared flow residuals. 未提供目标时，只能写 We fitted the model to the observed flows. 再向作者索要目标函数。

**结果**　Figure 3 shows the results of the sensitivity analysis.

若图中仅展示参数增大时等待增长、设施数固定，可写 With staffing held fixed, the predicted waiting time rose as the arrival rate increased (Figure 3). 若图中同时发生扩容则不可加 held fixed。

**建议**　We recommend immediate expansion.

仅当模型给出容量阈值、预算及负责主体时，才能具体写 The operator should open a second desk when the predicted wait exceeds the service target. 若没有“第二台”这个方案，把动作和门槛列为待确认项。
