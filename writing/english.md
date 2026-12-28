# 美赛英文写作｜把模型、结果和判断写清楚

**先写清哪一个结果改变了你的判断，再修改句子。** 一句自然的研究英语通常能让评委知道谁做了什么、依据哪些记录、结论对哪些对象成立。语言修改应恢复团队实际的分析过程，保留引用、工具使用记录和不确定性。不能通过措辞判断作者身份，也不应为了追求检测分数去替换事实、隐藏工具使用或故意制造错误。

[可搜索的 30 组表达卡](phrases.json) · [四道实证练习](../methods/studies/README.md) · [当届 COMAP 竞赛与 AI 规则](https://contest.comap.com/undergraduate/contests/mcm/instructions.html)

## 一段摘要怎样从空泛变成可核验

**初稿**

> With the rapid development of modern sports, momentum has become increasingly important. We establish an innovative and comprehensive mathematical model and successfully verify its excellent performance. Finally, some valuable suggestions are put forward.

这段话缺少三个关键判断。势头是怎样定义的，所谓优秀相对于哪条基线，多少改善足以让教练改变行动。打开 [2024 C 的原始结果](../methods/studies/2024C/results.json)，把模型真正做过的工作列出来。

| 写作问题 | 这次实验中能说的事实 |
|---|---|
| 团队关心什么 | 加入之前各分的表现，能否预测下一分谁赢 |
| 怎样防止偷看结果 | 用更早轮次拟合，逐轮预测第 4 轮至决赛。当前分开打前只使用发球方与已结束的分 |
| 结果与谁比较 | 在 15 场、3,496 分上，比较只含发球优势的概率与增加近期状态的概率 |
| 改善多大 | 逐场等权 Brier 分数从 0.219112 降到 0.218705 |
| 证据有多强 | 配对自举差值区间跨零，球员还可能跨轮重复出现 |
| 这意味着什么 | 近期表现可提示需要回看的片段，单凭它改变战术的依据很弱 |

**改稿**

> Can a short run of good play help a coach anticipate the next point? We estimated the serving advantage from earlier rounds and added a running measure of performance relative to that baseline. Across 3,496 points in 15 held-out matches, the mean match-level Brier score fell from 0.219112 to 0.218705. The 95% paired bootstrap interval for the change ranged from −0.001177 to +0.000275. We would use this signal to select passages for video review and seek further evidence before changing tactics.

这段只覆盖实验中的一个问题。完整摘要应按题面覆盖其余必答项。问题句开头可换成直接陈述，前提是读者仍能迅速找到目标。

## 一次实用的四遍修改

1. **追数字。** 给每个数标明本地证据位置、单位、分母、有效位数和样本范围。先检查结果表与脚本，再修改英文。复制另一个任务的数字会让句子失去依据。
2. **追动作。** 把不含信息的名词串换成可复核动词。若训练时先按船型分组，就写 *We kept each variant in one fold.* 若主体不重要，直接以数据作主语也自然。方法段保留能复现的顺序，参考 [Manchester 对方法段的说明](https://www.phrasebank.manchester.ac.uk/describing-methods/)。
3. **追边界。** 对观察结果可直接用 *fell, rose, differed, exceeded*。对解释可用 *may reflect, is consistent with, could arise from*。只有识别假设成立时才写因果作用。对预测区间、参数置信区间、贝叶斯可信区间和可行范围分别命名。参考 [Manchester 对谨慎表达的说明](https://www.phrasebank.manchester.ac.uk/using-cautious-language/)。
4. **按读者删改。** 摘要留下重要数字和行动含义，方法留给复现者，备忘录写决策者能执行的措施与触发条件。删除不增加信息的铺垫与重复转折。可参阅 [Purdue OWL 精简原则](https://owl.purdue.edu/owl/general_writing/academic_writing/conciseness/)与 [George Mason 写作中心](https://writingcenter.gmu.edu/writing-resources/general-writing-practices/writing-concisely)。

## 术语与常见误差

| 你要说的事 | 英语中可以怎么写 | 先核实 |
|---|---|---|
| 同一数据上的两个模型 | *The mean absolute error fell from … to …* | 两者使用相同样本、目标单位和权重 |
| 在样本外有效 | *On the held-out variants, …* | 是留出行、实体、地区还是整个年份 |
| 控制其他变量后的关联 | *At a fixed length and age, … was associated with …* | 模型确实控制过这些变量，并有足够共同支持 |
| 发现一个可行方案 | *The best feasible plan we found cost …* | 求解时限、最佳界和可行性复核。只有获得证明才写最优 |
| 不确定性 | *The interval for the difference included zero.* | 区间针对差值还是单一参数，重抽单位是什么 |
| 结果尚不可确定 | *The data do not distinguish between … and …* | 展示两个能生成相同观测的机制或解 |
| 条件建议 | *If demand exceeds …, open … and reassess after …* | 阈值来源、责任主体、预算以及复评期限 |

**数字写法。** 从 20% 到 25% 时，绝对变化是 *5 percentage points*，相对增长为 *25%*。对 Brier 分数差，通常直接写原尺度变化。极小概率不应四舍五入成 p=0。区间端点符号与差值方向统一，金额优先明示 USD。

**时态与主语。** 执行过的流程用过去时，符号定义和图表所示事实常用现在时，建议和未验证的外推用条件表达。团队的实际选择可写 *we*。被动语态适用于处理对象更重要的地方，无需统一改为主动。图文安排可参照 [Manchester 结果写作](https://www.phrasebank.manchester.ac.uk/reporting-results/)和[讨论写作](https://www.phrasebank.manchester.ac.uk/discussing-findings/)。

## 30 组逐句对照

每条初稿都是特意构造的常见写作问题。改稿为本地实验的新写示例，链接指向对应代码、表格、结果或解读。参考资料用于学习表达功能，未将其中的整句用作模板。搜索时可按中文类别或编号定位。

### 摘要

**en-01** · [核对依据](../methods/studies/2023Y/results.json)

初稿　Our team built a comprehensive and effective model for second-hand boats.

改稿　We tested the pricing model on sailboat variants it had never seen. Its mean absolute error was USD 50,294 per listing.

开头直接交代外推对象、评价指标与单位。判断是否足够准确还需结合经纪人的容忍范围。

**en-02** · [核对依据](../methods/studies/2024C/results.json)

初稿　The proposed framework successfully captures the essence of momentum.

改稿　Across 15 held-out matches, adding recent form reduced the mean Brier score from 0.219112 to 0.218705. The paired interval for the change included zero.

同时报告改善量和证据强度。预测增益很小，摘要不应扩写成已经证实心理势头。

**en-03** · [核对依据](../methods/studies/2026C/results.json)

初稿　Our novel approach accurately recovers the hidden votes.

改稿　For the contestant eliminated in season 5, week 9, any fan share from 0% to 25.21% could explain the result under the assumed rule.

逆问题先说明能识别到什么程度。下界和上界描述一组可能值，没有给真实票数赋予概率。

### 假设

**en-04** · [核对依据](../methods/studies/2026C/README.md)

初稿　For simplicity, we make some reasonable assumptions.

改稿　We treated the judge and audience shares as equally weighted in seasons 3–27 and allowed ties at the elimination threshold.

指出适用赛季、合并规则和并列处理。若改变这些条件，必须重新计算边界。

**en-05** · [核对依据](../methods/studies/2025C/README.md)

初稿　We assume that every country participates in the Games.

改稿　We assigned zero medals to an eligible label when it was absent from an edition’s medal table. This convention combines nonparticipation with participation without a medal.

把无法从数据中分离的两种情况明确写出。这里对奖牌数量作编码，没有假设全部参赛。

**en-06** · [核对依据](../methods/studies/2024C/README.md)

初稿　All samples are independent, which ensures the validity of our results.

改稿　We resampled whole matches to keep points from the same match together. Returning players may still link outcomes across rounds.

说明独立性近似发生在哪一层，以及剩余相关性来自哪里。避免把重抽样方法当成独立性的证明。

### 方法

**en-07** · [核对依据](../methods/studies/2023Y/run.py)

初稿　A regression analysis was conducted to obtain the corresponding results.

改稿　We fitted ridge regression to log asking prices using length, age, hull type, make and region. We also allowed age and log length to have different slopes for the two hull types.

给出目标尺度、核心变量和交互。正文公式中还需列年龄平方项及惩罚强度，方便复算。

**en-08** · [核对依据](../methods/studies/2025C/run.py)

初稿　First of all, the historical data were fully utilized.

改稿　For each edition, we weighted the three preceding medal counts by 0.50, 0.30 and 0.20, starting with the most recent Games.

直接交代时间方向和权重顺序。读者可以用任意一行数据手算，加权依据可另写为待检验的假设。

**en-09** · [核对依据](../methods/studies/2026C/run.py)

初稿　An advanced algorithm was employed to calculate the votes.

改稿　We minimized and maximized the eliminated contestant’s share subject to two requirements. Shares had to sum to one, and the eliminated contestant could not outrank a survivor on the combined score.

用优化动作和约束解释算法实际做了什么。公式再补上每个份额非负的条件。

### 数据

**en-10** · [核对依据](../methods/studies/2023Y/results.json)

初稿　After careful cleaning, we obtained high-quality data.

改稿　The workbook contained 3,491 listings. Normalizing names and whitespace raised the number of duplicate rows from 72 to 82.

用可核对的计数代替质量评价。缺少唯一船只编号时，重复行不一定代表同一条广告。

**en-11** · [核对依据](../methods/studies/2024C/README.md)

初稿　The whole data set was randomly divided into training and test sets.

改稿　We trained on earlier rounds and evaluated rounds 4–7 in sequence. The held-out matches contained 3,496 points.

写清哪些记录在预测时可见。按历史轮次向前推，比逐分随机拆分更贴近实战预测。

**en-12** · [核对依据](../methods/studies/2026C/README.md)

初稿　We removed irrelevant records and outliers.

改稿　Of 248 scored weeks, we excluded 50 with no recorded elimination, 24 with multiple eliminations and 13 with an active contestant marked as withdrawn. That left 161 weeks.

按互斥原因列清每类排除数量，读者可以直接核对总数。还要交代赛季区间和回顾性筛选。

### 图表

**en-13** · [核对依据](../methods/studies/2023Y/results.json)

初稿　As can be clearly seen from the figure, the results are very good.

改稿　The left panel gives each boat variant equal weight. On that basis, ridge regression reduced mean absolute error from USD 156,234 for the hull-type median to USD 65,425.

先交代图中权重，再挑与结论有关的一组比较。这样不会把船型等权和挂牌等权的误差混读。

**en-14** · [核对依据](../methods/studies/2025C/backtest.csv)

初稿　Figure 1 shows a fluctuating trend in the predictions.

改稿　The two lines cross several times. The three-edition forecast had a higher total-medal error in 2012 and 2016, then a lower error in 2020 and 2024.

让读者看到方法优劣在哪些届次发生变化。图中比较的是误差，不能把曲线说成实际奖牌数。

**en-15** · [核对依据](../methods/studies/2026C/README.md)

初稿　The dots represent the true voting percentages for each contestant.

改稿　Each line spans the feasible fan shares for one contestant. The dots mark a single allocation that satisfies all constraints at once.

区分单人边界与联合可行方案。图注要说明点的生成方式，避免暗示观测到了真实票数。

### 结果

**en-16** · [核对依据](../methods/studies/2025C/results.json)

初稿　There was a significant improvement in prediction accuracy.

改稿　Across five editions, the mean error in total medals fell from 2.900 to 2.872 medals per eligible delegation.

写清比较对象、评价范围和误差单位。没有显著性检验时避免使用 statistically significant。

**en-17** · [核对依据](../methods/studies/2023Y/results.json)

初稿　The model performs well regardless of the market.

改稿　When we withheld one market at a time, listing-level MAE ranged from USD 61,611 in Europe to USD 68,205 in the United States.

给出按市场外推的误差上下界。不同市场的船型重叠率仍需在正文讨论。

**en-18** · [核对依据](../methods/studies/2024C/results.json)

初稿　Winning streaks were obviously caused by momentum.

改稿　The same player won adjacent points 53.54% of the time on average across matches. The corresponding mean under the conditional shuffle was 54.29%.

把相邻两分的统计事实与心理解释分开。检验保留发球位置与各条件下的得分总量。

### 验证

**en-19** · [核对依据](../methods/studies/2023Y/run.py)

初稿　Cross-validation proves that the proposed model is robust.

改稿　We assigned every listing for a given variant to the same fold. The resulting test measured how well the model priced unfamiliar variants.

说明防止泄漏的分组键，以及该实验能支持哪种外推。另一个市场仍需独立验证。

**en-20** · [核对依据](../methods/studies/2024C/results.json)

初稿　Sensitivity analysis demonstrated outstanding stability.

改稿　Changing the smoothing span from 6 to 24 points shifted the mean Brier difference from −0.000309 to −0.000643. Both estimates favored the added feature.

说明扰动范围、原始数值与方向。方向一致不代表效果量完全不变，也不能据此认定统计显著。

**en-21** · [核对依据](../methods/studies/2026C/run.py)

初稿　The software gave the correct answer.

改稿　We checked the elimination bounds in all 161 weeks by solving a separate one-dimensional equation for the upper endpoint. Each result agreed with the linear program to within 0.0000001.

用独立推导说明核验对象、覆盖范围和误差容许值。数值一致与真实世界预测准确是两项不同主张。

### 不确定性

**en-22** · [核对依据](../methods/studies/2024C/results.json)

初稿　The confidence level of our tennis model is 95%.

改稿　The 95% paired bootstrap interval for the match-level Brier difference ran from −0.001177 to +0.000275. It includes both a small gain and a small loss.

置信区间修饰的是指定估计量。注明差值方向、配对单位与是否跨零。

**en-23** · [核对依据](../methods/studies/2023Y/results.json)

初稿　The interval estimates guarantee reliable predictions for all boats.

改稿　The bands covered every listing for 91.74% of held-out catamaran variants. Their median width was USD 526,272 per listing.

同时报告覆盖率和宽度。整组覆盖与单条覆盖不是同一指标，区间过宽也可能难以指导报价。

**en-24** · [核对依据](../methods/studies/2025C/results.json)

初稿　The prediction interval applies equally well to all countries.

改稿　In 2024 the empirical total-medal bands covered 95.45% of eligible labels. Coverage fell to 88.46% among labels forecast to win at least ten medals.

总体覆盖与高预测量组的覆盖应分别报告。基于历史误差的经验范围不提供跨届保证。

### 局限

**en-25** · [核对依据](../methods/studies/2025C/results.json)

初稿　Due to limited time, our model still needs improvement.

改稿　The eligibility rule omitted ten medal-winning labels in 2024. Together they accounted for thirteen medals outside our evaluation.

指出边界如何改变误差分母。遗漏标签可能来自队名变化，尚不能直接解读为首次获奖。

**en-26** · [核对依据](../methods/studies/2023Y/README.md)

初稿　Our model can be applied to any country or region.

改稿　The workbook contains no Hong Kong listings. Estimating a local premium would require comparable boats listed there over the same period.

把外推边界与需要新增的数据配对。不同时间、装备、船况仍可能使价格不可比。

**en-27** · [核对依据](../methods/studies/2026C/README.md)

初稿　Although there are some limitations, the model is still excellent.

改稿　Multiplying every vote count by the same positive constant leaves the shares unchanged. The elimination record therefore cannot identify the total vote count.

用一个可验证的数学不变性解释为什么信息不足。它比笼统承认存在不足更有说服力。

### 建议

**en-28** · [核对依据](../methods/studies/2023Y/README.md)

初稿　We suggest that relevant departments should take effective measures.

改稿　Before quoting a Hong Kong price, the broker should match local listings by hull type, make, variant and build year, then check equipment and condition.

建议要有执行主体、时间、操作和复核点。把香港市场的资料缺口落实为采样任务。

**en-29** · [核对依据](../methods/studies/2024C/README.md)

初稿　Coaches should pay more attention to momentum.

改稿　A coach could use the running score to flag passages for video review. The small change in prediction error gives little basis for changing tactics on that signal alone.

把证据强度与行动成本匹配。视频回看是一项低成本建议，尚未检验它是否改进胜率。

**en-30** · [核对依据](../methods/studies/2025C/README.md)

初稿　In conclusion, we recommend a more scientific prediction system.

改稿　Before forecasting first medals, reconcile delegation names across editions and identify entrants with prior appearances but no medals. Evaluate this group separately.

用可执行的数据核对和评估任务收尾。新标签、历史首次获牌和新参赛者需要区分。

## 可复制的审稿任务

> 你是队内英文审稿人。阅读这一段及我附上的结果文件，按原段落顺序改写。先返回“主张、计算依据、单位和分母、是否有证据”四列表。无法核实的部分列为需补证，不填造数字。然后给一版精简英文，保留符号、公式引用、图表编号、原始结论方向和证据边界。用中文指出三处最影响理解的改动，说明哪些地方需要建模同学确认。若原文把关联写成因果、把可行解写成最优、或把可行范围写成概率区间，请标出并改正。按当届规定保留工具使用记录。

每次复核时记下实际工具、版本、用途、输入输出和团队核验方式，按[当届 COMAP 说明](https://contest.comap.com/undergraduate/contests/mcm/instructions.html)处理引用及 AI 使用报告。表述准确、读者可复算、团队能自行解释，是最后三项检查。
