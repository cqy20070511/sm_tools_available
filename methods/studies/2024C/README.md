# 2024 C｜网球上一分的表现，能改善下一分预测吗？

**15 场按轮次留出的比赛中，加入近期表现后有 9 场改善。** 平均 Brier 分数从 0.219112 降至 0.218705，逐场配对差的新模型减基线值为 −0.000407。按场重抽的 95% 区间从 −0.001177 到 +0.000275，包含零。这份结果只支持很小且不确定的预测改善。

![决赛近期超额赢分与留出比赛分数差](results.png)

[官方题目和数据](https://www.comap.org/membership/member-resources/item/momentum-in-tennis) · [代码](run.py) · [逐场核对表](matches.csv) · [统计结果](results.json) · [矢量图](results.svg)

在项目根目录运行 `.venv\Scripts\python.exe methods\studies\2024C\run.py`。数据含 31 场、7,284 分。脚本核验场次与分序号的组合唯一，并按场内分序排列。

## 预测时允许知道什么

每轮只用更早轮次训练。例如第 4 轮只看第 3 轮，决赛使用第 3 至 6 轮。第 4 轮到决赛共留出 15 场、3,496 分。每场开始将近期表现清零。第 t 分开局可使用发球方以及之前的结果，当前分结果、回合拍数和当分跑动距离均不得进入预测。

1. 从训练轮次得到发球者的赢分率 r。球员 1 发球时 pₜ=r，接发球时 pₜ=1−r。
2. 记 yₜ 为球员 1 是否赢分。上一分后的近期状态为 mₜ=(1−α)mₜ₋₁+α(yₜ−pₜ)，α=2/(12+1)。左图只绘制开局时已知的 mₜ₋₁。
3. 新预测满足 logit(qₜ)=logit(pₜ)+βmₜ₋₁。训练时最小化二元负对数似然加 β²/2，只新增一个系数。β=0 可精确恢复原基线。
4. [Brier 分数](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html)取预测概率与实际 0/1 结果的均方差，越小越好。每场分别计算再按场等权，避免长场主导。将跨度改成 6、24，平均差为 −0.000309、−0.000643。

## 连赢是否异常

作为另一项描述性检验，保留每场的发球方顺序以及两种发球条件下各自的赢分总数，只在同一场、同一发球方的位置之间交换赢分标签，做 1,999 次置换。统计量取各场相邻两分由同一人赢得的比例，再按场平均。

真实比例为 **53.54%**，置换均值为 **54.29%**，条件零分布中间 95% 为 53.18% 至 55.38%。针对“比随机更多连赢”的单侧随机化 p 值为 0.9085。观察不到超额连赢，仍然无法排除球员状态存在时变性。

**局限。** 置换固定了发球顺序，未重建网球计分与换发的完整生成机制。一个球员在多轮出现，训练数据也相互重叠，逐场 5,000 次重抽区间只适合作为误差波动参考。还需补充球员长期水平、更严格的转折点定义及跨赛事测试，才足以回答题面全部问题。

## 英文写作示例

> We trained each model on earlier rounds and evaluated the next round one point at a time. Adding a lagged measure of recent form reduced the mean match-level Brier score by 0.000407 across 15 matches. The paired bootstrap interval included zero. The estimated gain was too small and uncertain to justify changing coaching decisions on its own.
