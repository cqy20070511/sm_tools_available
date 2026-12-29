## 输入

[演示表](../assets/observations.csv) 含 5 行观测。希望知道模型相对基准在测试集是否更准，各站点表现是否一致。

## 交付片段

**测试集平均误差降低，但两个站点方向不同。** 4 条测试记录中，第 6 行缺基准预测，只能比较第 3–5 行。模型与基准的 MAE 分别为 1.00 和 1.33，按未舍入值下降 25%。A 站的绝对误差减少 2，B 站则平均增加 0.5。只有两个站点，暂不能把总体改善推广到新站点。

Across the three test observations with paired predictions, the model reduced MAE by 25% relative to the baseline (1.00 versus 1.33). The gain was confined to site A. At site B, the model increased MAE by 0.50.

依据为 metrics.csv 的 split / test 行及 residuals.csv 的 source_row 3–6。
