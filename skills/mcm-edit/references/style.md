# 从语料观察到修改选择

九类写法摘自工作台公开表达索引的归纳说明。只借结构，计数描述索引内部的覆盖情况，不代表评委偏好、录取概率或应有词频。

## 谁做了什么

用 We 加具体动词说明主动选择。比如拟合参数用 fit，说明检验方式用 evaluate。需要突出数据或对象时，可换它们作主语。

索引中涉及 44 篇的 710 条记录。可关注 句首 We 或 Our。

## 先说目的再说做法

前半句交代目的，主句说明动作。执行动作的主体应和目的短语的隐含主语一致。句首 to 也可能是介词，需结合原文判断。

索引中涉及 43 篇的 267 条记录。可关注 句首 To … 或 In order to …。

## 交代假设

把假设、适用条件和理由分开。声明简化时，说明它影响了哪一项计算。

索引中涉及 34 篇的 144 条记录。可关注 we assume、assuming、for simplicity 等。

## 让图表支持判断

图号只告诉读者去哪里看。正文还要指出变化发生在哪组、差距有多大。

索引中涉及 40 篇的 373 条记录。可关注 编号图表或 as shown in。

## 说明对照对象

先对齐基准、指标和时间范围，再写组间差异。同一个数字用 by 表示变化量，用 to 表示终值。

索引中涉及 34 篇的 100 条记录。可关注 compared with、relative to、whereas 等。

## 控制论断强度

把直接观察到的结果和对机制的推断分开。存在其他解释时，保留 may 或 suggest 的语气。情态动词也可表示能力。

索引中涉及 43 篇的 327 条记录。可关注 may、might、could、suggest 等。

## 检验稳定性

交代改动哪个输入、改了多少、观察哪个输出。若只检查了有限情景，结论也应限制在这些情景内。

索引中涉及 38 篇的 203 条记录。可关注 sensitivity、robustness、uncertainty 等。

## 把上下句接起来

确认两句是转折、推论还是递进，再选择连接方式。若下一问用到前一问的估计值，直接指出这个输入更清楚。

索引中涉及 44 篇的 588 条记录。可关注 句首 however、therefore、based on 等。

## 把发现转成建议

建议中给出行动人和触发条件。若情景变了会推翻选择，再写一句何时复核。

索引中涉及 15 篇的 21 条记录。可关注 we recommend、we suggest 等。

# 迁移练习 · 30 组自编改写

取自工作台 writing/phrases.json 的四套计算练习。每个“改写”使用原练习提供的事实，补充的数字无法从原句推断。处理新题先核对相应材料，绝不移植本页数字或引用。路径仅供在原工作台定位练习，当前包无需外部文件即可使用。

## en-01 · 摘要

原稿\
Our team built a comprehensive and effective model for second-hand boats.

结合原实验记录后\
We tested the pricing model on sailboat variants it had never seen. Its mean absolute error was USD 50,294 per listing.

开头直接交代外推对象、评价指标与单位。判断是否足够准确还需结合经纪人的容忍范围。（原练习 methods/studies/2023Y/results.json）

## en-02 · 摘要

原稿\
The proposed framework successfully captures the essence of momentum.

结合原实验记录后\
Across 15 held-out matches, adding recent form reduced the mean Brier score from 0.219112 to 0.218705. The paired interval for the change included zero.

同时报告改善量和证据强度。预测增益很小，摘要不应扩写成已经证实心理势头。（原练习 methods/studies/2024C/results.json）

## en-03 · 摘要

原稿\
Our novel approach accurately recovers the hidden votes.

结合原实验记录后\
For the contestant eliminated in season 5, week 9, any fan share from 0% to 25.21% could explain the result under the assumed rule.

逆问题先说明能识别到什么程度。下界和上界描述一组可能值，没有给真实票数赋予概率。（原练习 methods/studies/2026C/results.json）

## en-04 · 假设

原稿\
For simplicity, we make some reasonable assumptions.

结合原实验记录后\
We treated the judge and audience shares as equally weighted in seasons 3–27 and allowed ties at the elimination threshold.

指出适用赛季、合并规则和并列处理。若改变这些条件，必须重新计算边界。（原练习 methods/studies/2026C/README.md）

## en-05 · 假设

原稿\
We assume that every country participates in the Games.

结合原实验记录后\
We assigned zero medals to an eligible label when it was absent from an edition’s medal table. This convention combines nonparticipation with participation without a medal.

把无法从数据中分离的两种情况明确写出。这里对奖牌数量作编码，没有假设全部参赛。（原练习 methods/studies/2025C/README.md）

## en-06 · 假设

原稿\
All samples are independent, which ensures the validity of our results.

结合原实验记录后\
We resampled whole matches to keep points from the same match together. Returning players may still link outcomes across rounds.

说明独立性近似发生在哪一层，以及剩余相关性来自哪里。避免把重抽样方法当成独立性的证明。（原练习 methods/studies/2024C/README.md）

## en-07 · 方法

原稿\
A regression analysis was conducted to obtain the corresponding results.

结合原实验记录后\
We fitted ridge regression to log asking prices using length, age, hull type, make and region. We also allowed age and log length to have different slopes for the two hull types.

给出目标尺度、核心变量和交互。正文公式中还需列年龄平方项及惩罚强度，方便复算。（原练习 methods/studies/2023Y/run.py）

## en-08 · 方法

原稿\
First of all, the historical data were fully utilized.

结合原实验记录后\
For each edition, we weighted the three preceding medal counts by 0.50, 0.30 and 0.20, starting with the most recent Games.

直接交代时间方向和权重顺序。读者可以用任意一行数据手算，加权依据可另写为待检验的假设。（原练习 methods/studies/2025C/run.py）

## en-09 · 方法

原稿\
An advanced algorithm was employed to calculate the votes.

结合原实验记录后\
We minimized and maximized the eliminated contestant’s share subject to two requirements. Shares had to sum to one, and the eliminated contestant could not outrank a survivor on the combined score.

用优化动作和约束解释算法实际做了什么。公式再补上每个份额非负的条件。（原练习 methods/studies/2026C/run.py）

## en-10 · 数据

原稿\
After careful cleaning, we obtained high-quality data.

结合原实验记录后\
The workbook contained 3,491 listings. Normalizing names and whitespace raised the number of duplicate rows from 72 to 82.

用可核对的计数代替质量评价。缺少唯一船只编号时，重复行不一定代表同一条广告。（原练习 methods/studies/2023Y/results.json）

## en-11 · 数据

原稿\
The whole data set was randomly divided into training and test sets.

结合原实验记录后\
We trained on earlier rounds and evaluated rounds 4–7 in sequence. The held-out matches contained 3,496 points.

写清哪些记录在预测时可见。按历史轮次向前推，比逐分随机拆分更贴近实战预测。（原练习 methods/studies/2024C/README.md）

## en-12 · 数据

原稿\
We removed irrelevant records and outliers.

结合原实验记录后\
Of 248 scored weeks, we excluded 50 with no recorded elimination, 24 with multiple eliminations and 13 with an active contestant marked as withdrawn. That left 161 weeks.

按互斥原因列清每类排除数量，读者可以直接核对总数。还要交代赛季区间和回顾性筛选。（原练习 methods/studies/2026C/README.md）

## en-13 · 图表

原稿\
As can be clearly seen from the figure, the results are very good.

结合原实验记录后\
The left panel gives each boat variant equal weight. On that basis, ridge regression reduced mean absolute error from USD 156,234 for the hull-type median to USD 65,425.

先交代图中权重，再挑与结论有关的一组比较。这样不会把船型等权和挂牌等权的误差混读。（原练习 methods/studies/2023Y/results.json）

## en-14 · 图表

原稿\
Figure 1 shows a fluctuating trend in the predictions.

结合原实验记录后\
The two lines cross several times. The three-edition forecast had a higher total-medal error in 2012 and 2016, then a lower error in 2020 and 2024.

让读者看到方法优劣在哪些届次发生变化。图中比较的是误差，不能把曲线说成实际奖牌数。（原练习 methods/studies/2025C/backtest.csv）

## en-15 · 图表

原稿\
The dots represent the true voting percentages for each contestant.

结合原实验记录后\
Each line spans the feasible fan shares for one contestant. The dots mark a single allocation that satisfies all constraints at once.

区分单人边界与联合可行方案。图注要说明点的生成方式，避免暗示观测到了真实票数。（原练习 methods/studies/2026C/README.md）

## en-16 · 结果

原稿\
There was a significant improvement in prediction accuracy.

结合原实验记录后\
Across five editions, the mean error in total medals fell from 2.900 to 2.872 medals per eligible delegation.

写清比较对象、评价范围和误差单位。没有显著性检验时避免使用 statistically significant。（原练习 methods/studies/2025C/results.json）

## en-17 · 结果

原稿\
The model performs well regardless of the market.

结合原实验记录后\
When we withheld one market at a time, listing-level MAE ranged from USD 61,611 in Europe to USD 68,205 in the United States.

给出按市场外推的误差上下界。不同市场的船型重叠率仍需在正文讨论。（原练习 methods/studies/2023Y/results.json）

## en-18 · 结果

原稿\
Winning streaks were obviously caused by momentum.

结合原实验记录后\
The same player won adjacent points 53.54% of the time on average across matches. The corresponding mean under the conditional shuffle was 54.29%.

把相邻两分的统计事实与心理解释分开。检验保留发球位置与各条件下的得分总量。（原练习 methods/studies/2024C/results.json）

## en-19 · 验证

原稿\
Cross-validation proves that the proposed model is robust.

结合原实验记录后\
We assigned every listing for a given variant to the same fold. The resulting test measured how well the model priced unfamiliar variants.

说明防止泄漏的分组键，以及该实验能支持哪种外推。另一个市场仍需独立验证。（原练习 methods/studies/2023Y/run.py）

## en-20 · 验证

原稿\
Sensitivity analysis demonstrated outstanding stability.

结合原实验记录后\
Changing the smoothing span from 6 to 24 points shifted the mean Brier difference from −0.000309 to −0.000643. Both estimates favored the added feature.

说明扰动范围、原始数值与方向。方向一致不代表效果量完全不变，也不能据此认定统计显著。（原练习 methods/studies/2024C/results.json）

## en-21 · 验证

原稿\
The software gave the correct answer.

结合原实验记录后\
We checked the elimination bounds in all 161 weeks by solving a separate one-dimensional equation for the upper endpoint. Each result agreed with the linear program to within 0.0000001.

用独立推导说明核验对象、覆盖范围和误差容许值。数值一致与真实世界预测准确是两项不同主张。（原练习 methods/studies/2026C/run.py）

## en-22 · 不确定性

原稿\
The confidence level of our tennis model is 95%.

结合原实验记录后\
The 95% paired bootstrap interval for the match-level Brier difference ran from −0.001177 to +0.000275. It includes both a small gain and a small loss.

置信区间修饰的是指定估计量。注明差值方向、配对单位与是否跨零。（原练习 methods/studies/2024C/results.json）

## en-23 · 不确定性

原稿\
The interval estimates guarantee reliable predictions for all boats.

结合原实验记录后\
The bands covered every listing for 91.74% of held-out catamaran variants. Their median width was USD 526,272 per listing.

同时报告覆盖率和宽度。整组覆盖与单条覆盖不是同一指标，区间过宽也可能难以指导报价。（原练习 methods/studies/2023Y/results.json）

## en-24 · 不确定性

原稿\
The prediction interval applies equally well to all countries.

结合原实验记录后\
In 2024 the empirical total-medal bands covered 95.45% of eligible labels. Coverage fell to 88.46% among labels forecast to win at least ten medals.

总体覆盖与高预测量组的覆盖应分别报告。基于历史误差的经验范围不提供跨届保证。（原练习 methods/studies/2025C/results.json）

## en-25 · 局限

原稿\
Due to limited time, our model still needs improvement.

结合原实验记录后\
The eligibility rule omitted ten medal-winning labels in 2024. Together they accounted for thirteen medals outside our evaluation.

指出边界如何改变误差分母。遗漏标签可能来自队名变化，尚不能直接解读为首次获奖。（原练习 methods/studies/2025C/results.json）

## en-26 · 局限

原稿\
Our model can be applied to any country or region.

结合原实验记录后\
The workbook contains no Hong Kong listings. Estimating a local premium would require comparable boats listed there over the same period.

把外推边界与需要新增的数据配对。不同时间、装备、船况仍可能使价格不可比。（原练习 methods/studies/2023Y/README.md）

## en-27 · 局限

原稿\
Although there are some limitations, the model is still excellent.

结合原实验记录后\
Multiplying every vote count by the same positive constant leaves the shares unchanged. The elimination record therefore cannot identify the total vote count.

用一个可验证的数学不变性解释为什么信息不足。它比笼统承认存在不足更有说服力。（原练习 methods/studies/2026C/README.md）

## en-28 · 建议

原稿\
We suggest that relevant departments should take effective measures.

结合原实验记录后\
Before quoting a Hong Kong price, the broker should match local listings by hull type, make, variant and build year, then check equipment and condition.

建议要有执行主体、时间、操作和复核点。把香港市场的资料缺口落实为采样任务。（原练习 methods/studies/2023Y/README.md）

## en-29 · 建议

原稿\
Coaches should pay more attention to momentum.

结合原实验记录后\
A coach could use the running score to flag passages for video review. The small change in prediction error gives little basis for changing tactics on that signal alone.

把证据强度与行动成本匹配。视频回看是一项低成本建议，尚未检验它是否改进胜率。（原练习 methods/studies/2024C/README.md）

## en-30 · 建议

原稿\
In conclusion, we recommend a more scientific prediction system.

结合原实验记录后\
Before forecasting first medals, reconcile delegation names across editions and identify entrants with prior appearances but no medals. Evaluate this group separately.

用可执行的数据核对和评估任务收尾。新标签、历史首次获牌和新参赛者需要区分。（原练习 methods/studies/2025C/README.md）
