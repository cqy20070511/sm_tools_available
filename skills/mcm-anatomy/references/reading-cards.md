# 从六种获奖论文练习还原推理

以下是工作台据历史作者公开稿整理的独立笔记。链接用于手动核验，页码按 PDF 文件顺序。可离线阅读，无法取得原稿时请注明引用的是精读卡。

## 2022-A-2211470 · 从赛道条件到车队可执行的配速

第 14 页图 4–6 把东京赛道接到配速结果，第 17 页图 14 换赛道，第 18–19 页图 15–17 分别检查风和能量偏差，第 23 页转向车队指导。

迁移时先让读者明白决定是在特定条件下生成的，再改变环境条件和执行误差。问清同样大的误差落在不同路段是否同样重要。把正负偏差相加可能误判稳健性。

[公开稿](https://github.com/zhenxuhuang/MCM-ICM-2022/blob/b0a67a27741520bb41a97c5aabbeaadbf9710a51/%E6%95%B0%E6%A8%A1%E7%BE%8E%E8%B5%9BF%E5%A5%96%E8%AE%BA%E6%96%872211470.pdf) · [官方赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2022/results/2022_MCM_Problem_A_results.pdf#page=8)

## 2025-B-2524607 · 从方案编码到分时实施

第 9 页表 3 解读政策组合，第 13 页图 4 对照 16 种方案，表 4 头两项分数 0.8515 和 0.8433 之差为 0.0082。正文分别讨论 2035 年前后的提费安排。第 14 页图 5 继续分析新增支出，第 23 页写给管理方。

迁移到分阶段策略时给出何时切换、谁执行、转换成本及近似并列的处理。全阶段最优不能说明每年都优，尤其要核查排序是否因需求或权重变化而翻转。

[公开稿](https://github.com/Heath000/COMAP-2025-B-Fanalist/blob/9e4c10d4e487fa88f11e730a87ee674323c20af5/2524607.pdf) · [官方赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_MCM_Problem_B_Results.pdf#page=11)

## 2025-C-2510006 · 把两种不确定性拆开写

摘要谈稳定性，第 22 页图 22–26 调整置信水平，第 23 页表 8–9 改变相关参数。后者同一组扰动中，不同队伍的预测变化程度不同。

先分别给出区间构造和参数扰动的证据，再写哪一类对象对参数敏感。仅调整名义置信水平无法证明未来区间的实际覆盖率。

[公开稿](https://github.com/Nahuyiur/2025-MCM-ICM-Problem-C/blob/f0b6ea4a848842327f640c7e0a0fc96a5b7dd43e/papers/2025%20MCM%20Problem%20C%20paper%28Outstanding%20Winner%29.pdf) · [官方赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_MCM_Problem_C_Results.pdf#page=2)

## 2021-D-2107091 · 将局部网络关系转成可复核指标

第 7 页图 3 先给影响力分布，第 9 页图 4 缩小到局部网络。第 17 页图 13 对齐两条时间线，式 22–24 使用相邻窗口相似度变化构造短期和长期得分。表 7 比较同一影响者的不同跟随者，第 23 页换窗宽考察影响。

迁移时选一行重算，记录窗宽、步长和分母。另查流派整体趋势，避免把共同变化解释成单向因果。

[公开稿](https://github.com/liujiyaoFDU/2021-ICM-D-Outstanding/blob/ec839acb825e21a52c46492e8c079c6cb3b291b5/2107091.pdf) · [官方赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2021/results/2021_ICM%20Problem_D_Results.pdf#page=2)

## 2025-E-2515324 · 从机制图走到农户行动

第 5 页表 1 给符号与单位，第 8 页表 2 给参数。第 19 页图 10 连接食物网与氮循环，第 23 页图 13–14 对比药剂组合和竞争系数，第 25 页转化为秸秆利用与还田选择。

学习“符号 → 参数 → 机制 → 情景 → 行动”的顺序。第 23 页也交代参数估计受资料不足影响，迁移时要把模拟差异与田间观测分开表述。

[公开稿](https://github.com/LUKEQ420/MCM-ICM-2025-E-Nitrogen-Cycling-Model/blob/fb579acd7107706e055c8a10f921f9f56498a06a/paper/2515324.pdf) · [官方赛果](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2025/results/2025_ICM_Problem_E_Results.pdf#page=6)

## 2018-F-93036 · 先把结论交给决策者

第 2–3 页先给隐私保护备忘录，第 9 页图 1 回到模型，第 19 页表 5 定义数据用途向量，第 20 页图 8 比较不同人群在五个领域的信息价值。

备忘录的每个建议要能从后面模型追到输入和限制。图示若缺少可读尺度，不宜从柱高估算精确数值。不要将交易价值等同于损失或应得补偿。

[公开稿](https://github.com/ICM2018-TEAM93036/ICM2018-TEAM93036/blob/16be9b40cba2c08909fc66f3bc26c65ee4e85c92/93036.pdf) · [官方赛果](https://contest.comap.com/undergraduate/contests/mcm/contests/2018/results/2018_ICM_Problem_F_Results.pdf#page=2)
