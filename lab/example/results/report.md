# 实验数据核对与结果

共读取 72 行、5 列。0 个缺失单元格，0 行与先前记录重复。actual 有 72 个数值，均值为 74.9825 m，中位数为 74.92 m。同一批 72 行上模型 MAE 为 0.08812 m，RMSE 为 0.11153 m。基线 MAE 为 0.12097 m，基线减模型的差为 0.03285 m。最后一段 T4 的比较方向与总体相反，模型 MAE 为 0.096 m，基线为 0.08111 m。

## 数据和字段

来源 lake\_ontario.csv · utf-8 · 表头位于第 1 行。

group = season · target = actual · actual = actual · predicted = predicted · baseline = baseline · time\_col = date · unit = m

所有表格的空指标用横线表示。默认保留零值、重复行和潜在异常，不做插补。空白、NA、N/A、NaN、None、Null、部分 Excel 错误值、缺失、无数据、长破折号或双短横视为缺失。请核对类别代码是否与这些记号冲突。

## 需要复核的地方

- 8 个数值落在各列四分位边界之外。均保留，详查 flags.csv。
- 未识别训练或测试划分标签。需另查预测的生成方法，不能默认独立测试。

## 各列质量

| 列 | 类型 | 非缺失 | 缺失 | 不同值 | 无效数值 | 零值 | 潜在异常 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| date | text | 72 | 0 | 72 | — | — | — |
| season | text | 72 | 0 | 4 | — | — | — |
| actual | numeric | 72 | 0 | 53 | 0 | 0 | 4 |
| predicted | numeric | 72 | 0 | 72 | 0 | 0 | 0 |
| baseline | numeric | 72 | 0 | 53 | 0 | 0 | 4 |

## 数值摘要

| 列 | 有效 n | 均值 | 样本 SD | 最小值 | Q1 | 中位数 | Q3 | 最大值 | 均值 95% 参考区间 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| actual | 72 | 74.9825 | 0.34785 | 74.4 | 74.74 | 74.92 | 75.155 | 75.91 | (74.90076, 75.06424) |
| predicted | 72 | 74.9839 | 0.35835 | 74.37 | 74.69775 | 74.9225 | 75.18175 | 75.868 | (74.89969, 75.06811) |
| baseline | 72 | 74.98236 | 0.34805 | 74.4 | 74.74 | 74.92 | 75.155 | 75.91 | (74.90057, 75.06415) |

仅按可用数值逐列计算。数字编码、编号和年份未必适合取均值。每列有效数达到 4 时，在 Q1−1.5×IQR 和 Q3+1.5×IQR 之外的值会被标记。样本少于两条时不算样本标准差与均值区间。

## 分组比较

| 组别 | 列 | 有效 n | 不可用 | 均值 | 样本 SD | 中位数 | 均值 95% 参考区间 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DJF | actual | 18 | 0 | 74.80389 | 0.17964 | 74.83 | (74.71455, 74.89322) |
| MAM | actual | 18 | 0 | 75.11944 | 0.33298 | 75.14 | (74.95386, 75.28503) |
| JJA | actual | 18 | 0 | 75.22611 | 0.38765 | 75.155 | (75.03334, 75.41888) |
| SON | actual | 18 | 0 | 74.78056 | 0.22861 | 74.785 | (74.66687, 74.89424) |

## 预测误差与配对比较

逐行配对。共 72 行，排除 0 行不可用记录。如指定基线，模型和基线只使用实测、预测与基线三者均可用的行。

| 方法 | n | MAE | RMSE | 绝对误差中位数 | 平均残差 | R² | MAPE (%) | MAPE n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 模型 | 72 | 0.08812 | 0.11153 | 0.073 | -0.0014 | 0.89575 | 0.11738 | 72 |
| 基线 | 72 | 0.12097 | 0.1607 | 0.1 | 0.00014 | 0.78357 | 0.16107 | 72 |

残差 = 实测 − 预测，正值表示低估。R² 相对本批实测均值计算，可以为负。MAPE 只使用实测非零的配对行，接近零或无自然零点时应谨慎使用。

同一行的基线绝对误差减模型绝对误差，平均为 0.03285 m，均值 95% 参考区间 (0.01002, 0.05567)。相对基线的 MAE 改善率为 27.1527%。模型误差较小 42 行，相同 0 行，较大 30 行。

| 切分 | 范围 | n | 模型 MAE | 模型 RMSE | 基线 MAE | 改善量 |
| --- | --- | --- | --- | --- | --- | --- |
| time | T1 | 18 | 0.10417 | 0.12549 | 0.16333 | 0.05917 |
| time | T2 | 18 | 0.08361 | 0.11576 | 0.15556 | 0.07194 |
| time | T3 | 18 | 0.06872 | 0.08889 | 0.08389 | 0.01517 |
| time | T4 | 18 | 0.096 | 0.11271 | 0.08111 | -0.01489 |
| group | DJF | 18 | 0.06794 | 0.08187 | 0.07333 | 0.00539 |
| group | MAM | 18 | 0.11472 | 0.15118 | 0.15944 | 0.04472 |
| group | JJA | 18 | 0.10133 | 0.11357 | 0.12333 | 0.022 |
| group | SON | 18 | 0.0685 | 0.08543 | 0.12778 | 0.05928 |

总体指标覆盖文件中全部可用行，包括文件内标为训练的数据。若有 split 列，请单独查看留出集。逐行误差和排除原因在 residuals.csv。

## 时间验证诊断

识别为 datetime，有 72 个不同时间点。同组逆序 0 次，重复时点 0 条，缺失 0 条，无效 0 条。

| 窗口 | 最早时点 | 最晚时点 | 行数 |
| --- | --- | --- | --- |
| T1 | 2017-01-01T00:00:00+00:00 | 2018-06-01T00:00:00+00:00 | 18 |
| T2 | 2018-07-01T00:00:00+00:00 | 2019-12-01T00:00:00+00:00 | 18 |
| T3 | 2020-01-01T00:00:00+00:00 | 2021-06-01T00:00:00+00:00 | 18 |
| T4 | 2021-07-01T00:00:00+00:00 | 2022-12-01T00:00:00+00:00 | 18 |

按不同时间点顺序分成至多四段，同一时间点不拆开。它用于检查已有结果随时间的变化。要证明可外推，需要按时间切分，每一折在历史窗口内完成特征、归一化与调参，再在之后的窗口检验。

## 解释与复现

95% 参考区间按均值 ± Student t 临界值 × 样本标准差 / √n 计算。配对差使用每行绝对误差差值。需观测相互独立、均值近似正态，未作多重比较校正。时间相关、面板、聚类或重复测量需改用分块或分组方法。不能由此推断因果或直接宣称显著。

请先核对单位、样本来源、划分和特征是否在预测时已知。替换原始数据时保留版本和生成方法，核对 results.json 的输入摘要与参数。

## English results draft

The input contained 72 nonblank records and 5 columns. We counted 0 missing cells and 0 repeated rows after trimming whitespace. Repeated rows and potential outliers were retained. No missing values were imputed.

For actual, the mean was 74.9825 m and the median was 74.92 m across 72 usable observations.

Across 4 groups with usable values of actual, the group means ranged from 74.78056 m in SON (n = 18) to 75.22611 m in JJA (n = 18).

Across 72 complete rows, the model had a mean absolute error (MAE) of 0.08812 m and a root mean squared error of 0.11153 m. The mean signed error, observed minus predicted, was -0.0014 m. We excluded 0 incomplete rows from this comparison.

On those same rows, the baseline MAE was 0.12097 m. The paired difference in MAE (baseline minus model) was 0.03285 m. The model had a smaller absolute error on 42 rows, tied on 0 and had a larger error on 30.

MAPE excluded 0 zero observations. This comparison describes the submitted predictions. It does not establish out-of-sample performance.

In the final time window (T4, n = 18), the model MAE was 0.096 m, compared with 0.08111 m for the baseline.

The time field contained 72 distinct usable values. Within the specified series, we found 0 backward steps and 0 repeated timestamps. Chronological summaries use the supplied predictions without refitting the model.

Where shown, 95% t intervals are unadjusted reference intervals for means. They assume independent observations and an adequate approximation to normality. Serial dependence or repeated measures require an analysis appropriate to that design.
