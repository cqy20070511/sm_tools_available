# 样图的证据与数据口径

## 历史数据

Based on free material from [GAPMINDER.ORG](https://www.gapminder.org/data/), [CC-BY](https://creativecommons.org/licenses/by/4.0/). Excerpt prepared by Jennifer Bryan. See the [source project](https://github.com/jennybc/gapminder), [variable definitions](https://jennybc.github.io/gapminder/reference/gapminder.html), [package description](https://github.com/jennybc/gapminder/blob/main/DESCRIPTION) and [attribution guidance](https://www.gapminder.org/free-material/).

[本地源表](gapminder.tsv) 是 [原始 TSV](https://github.com/jennybc/gapminder/blob/main/inst/extdata/gapminder.tsv) 的留档。上游整理包标注 CC0。原数据另按 Gapminder 的署名说明标示。文件包含 142 个国家或地区自 1952 至 2007 年每五年一次的观测，共 1,704 行，按原文件的五个洲别组分类。数据仅供历史演练，不反映当前水平。以 LF 换行计算的 SHA-256 为 `f74275b4a2f4a7c8e3a09a752f9d6e43d1759d78d5cbfdebaaa3e1a6efc68f78`。

| 图型 | 对原表所作变换 | 解释限制 |
| --- | --- | --- |
| line、heatmap | 按洲和年份取出生预期寿命中位数，热图选择七个年份 | 各国等权。大洋洲样本仅两国。 |
| band | 各年以全部 142 国计算中位数及第 10、90 百分位数 | 描述跨国差异，不能称为预测区间。 |
| scatter、hexbin | 通胀调整后人均 GDP（美元）取常用对数，对照寿命。散点取 2007 年，六边形用所有年份。 | 同一国家反复出现，计数不能当独立国家数。 |
| bar | 取样本内 2007 年人口最多的十国，人口单位换为百万人 | 仅代表样本内排序。 |
| paired | 取样本内 2007 年人口最多的八国，配对 1952 与 2007 年寿命 | 两端点未描述中间变化。 |
| interval、box | 2007 年五组的寿命中位数与四分位数，箱线图叠加逐国观测 | 箱须按 1.5 倍四分位距规则绘制。 |
| hist | 按国用 2007 年减 1952 年寿命，Sturges 规则分箱 | 展示样本频数，未估计未来分布。 |
| parity、residual | 把各国 2002 年的寿命值原样用作 2007 年的五年预测。与 2007 年实测值比较。 | 这是持平基准的单次历史回测，不能外推到新时期。 |

回测可独立复算。对每国取误差 e = 实测 − 预测。142 国的平均绝对误差约为 1.485 年，均方根误差约为 1.689 年，平均残差为 +1.3125 年。最后一项表明这个基准在该样本中平均偏低。见 [逐国输入](../samples/parity.csv) 和 [指标记录](../gallery/accessible/parity.json)。

## 模拟实验与示意

以下材料由 [本地生成脚本](../make_samples.py) 创建。数据、图题和方法不对应任何历年比赛的答案。随机部分按脚本顺序共享 NumPy 生成器，种子为 73，箱线的类别方向抖动另用 1407。

- **ecdf** 从三种对数正态分布各抽取 600 个送达时长。参数仅演示不同分布的比较。
- **calibration** 抽取 2,000 个均匀预测概率 p，以 0.08 + 0.73p 作为实际事件概率生成二元观测。设计了系统偏差，便于练习识别。
- **pareto** 成本 c 在 300 到 1,300 之间，延误按 5600/(c−125) + 3.4 加 Gamma 噪声构造。假定展示的 280 个样本均可行。工具不会自动鉴定约束。
- **tornado** 日成本等于里程乘燃料单价除以燃料经济性，加工时费、租赁和通行费。分别把一个输入降至 90% 或升至 110%，报告相对基准日成本的美元变化。基准参数和公式在脚本中。
- **route、sankey** 手工设计的三条平面路线和中心到地区的包裹流量表。路线总长基于折线，不代表实际道路里程。流量总数为 590。
- **flow** 原创验证流程示意。先划分数据，再拟合基准和候选模型，验证集选择完成后锁定方案，最后评估留出集。

练习时可直接引用本页的处理方法。若要把自行获取的数据用于正式比赛，应重新核实当年题目对数据来源、许可和时间窗口的限制，保存真实数据出处、预处理和分析记录。
