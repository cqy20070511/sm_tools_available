## 从比较结论追到相同的测试口径

**输入 · 虚构练习稿**

题面要求预测下一周需求并比较基准。摘要第 2 句为 “Our model significantly outperforms the baseline.” 正文表 3 给出同一组 20 个留出周的一周前预测，模型与季节基准的 MAE 分别为 8 和 10 件，未提供逐周误差。

**交付片段 · R02**

可以保留误差降低的方向和幅度。相对降幅为 (10−8)/10 = 20%。现有汇总值不能证明统计显著性。参考精读 2026-C-2627351 的 PDF 第 9、11 页，将历史复现与提前预测的样本口径分开。

建议替换为 “Across the 20 held-out weeks, our one-week-ahead forecasts reduced mean absolute error from 10 to 8 units relative to the seasonal baseline.”

验收时核对表头、预测起点和样本周列表。若要恢复显著性主张，需要逐周配对误差及考虑序列相关的推断结果。
