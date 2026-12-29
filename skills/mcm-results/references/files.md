# 输出文件与证据位置

| 首选文件 | 复核用途 |
|---|---|
| results.json | 读取 source 中的文件摘要、工作表、原行号与列名信息，以及 roles、warnings。先确认导入的是目标版本 |
| profile.csv、flags.csv | 逐列统计与无效值、离群定位。每列每类定位最多 5,000 处，计数仍覆盖整表 |
| tidy.csv | 依据 source_row、duplicate 回查原始位置。标记列名冲突时查看 results.json 的 tidy_columns |
| groups.csv、time_diagnostics.csv | 检查组样本数、逆序、重复时点、观测范围。按组或时间各自切片，不能推断已做交叉切片 |
| residuals.csv | paired=True 才纳入成对指标，unavailable 标出缺失角色。核对 source_row、residual、baseline_residual、absolute_error_reduction |
| metrics.csv | scope 为 overall、group、time 或 split。slice 是标签。预测任务先核实 split=test 的记录，overall 可能包含训练和调参。若要组内测试结果需先筛出真实测试行 |
| report.md、results_en.md、prompt.txt | 初步摘要和写作线索。检查分区、精度、单位、指代和限制后再使用。不可凭自动摘要断言泛化 |
| paired.json | 运行 paired.py 并指定输出时产生。核对单位、排除行、重抽次数、随机种子、方向和留一范围 |

无关的可选表不生成。执行后以脚本打印的实际目录为准，遇到同名结果可能新建子目录。读入支持 CSV、TSV 和 XLSX，每次选择一个矩形数据区域，原文件上限 50 MiB、25 万条数据、1000 列、300 万格。XLSX 读取已缓存值，不执行公式，也不追踪外链。

paired.py 是 Python 标准库脚本，要求 residuals.csv 具有 source_row、actual、predicted 和 baseline。若有 split 列则必须给出确切分区名。--cluster 作用于现有字段名，--independent-rows 需另有行独立依据。只在 paired 标为 False 时显式记录排除，无法解析或非有限的有效值会中止计算。
