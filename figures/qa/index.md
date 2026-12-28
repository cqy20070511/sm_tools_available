# 大字版样图与复核说明

与 [画廊](../gallery/index.html) 相同的 CSV，开启 `--paper`，每个图型采用推荐风格。以下文件用于排版试验，实际题目请换成团队的原始数据。PDF 和 SVG 保留矢量绘图元素。此处 PNG 以 160 dpi 预览，正式出图默认 300 dpi。源文件文字至少 12.5 pt，排版缩放后应再次核对。

| 图型 | 输入 | 文件 |
| --- | --- | --- |
| 多系列折线 | [历史数据统计](../samples/line.csv) | [PDF](line.pdf) · [SVG](line.svg) · [PNG](line.png) · [参数](line.json) |
| 区间带 | [历史数据统计](../samples/band.csv) | [PDF](band.pdf) · [SVG](band.svg) · [PNG](band.png) · [参数](band.json) |
| 分组散点 | [历史观测](../samples/scatter.csv) | [PDF](scatter.pdf) · [SVG](scatter.svg) · [PNG](scatter.png) · [参数](scatter.json) |
| 排序条形 | [历史数据统计](../samples/bar.csv) | [PDF](bar.pdf) · [SVG](bar.svg) · [PNG](bar.png) · [参数](bar.json) |
| 点估计与区间 | [历史数据统计](../samples/interval.csv) | [PDF](interval.pdf) · [SVG](interval.svg) · [PNG](interval.png) · [参数](interval.json) |
| 双端点比较 | [历史观测](../samples/paired.csv) | [PDF](paired.pdf) · [SVG](paired.svg) · [PNG](paired.png) · [参数](paired.json) |
| 箱线与观测点 | [历史观测](../samples/box.csv) | [PDF](box.pdf) · [SVG](box.svg) · [PNG](box.png) · [参数](box.json) |
| 经验累积分布 | [模拟实验](../samples/ecdf.csv) | [PDF](ecdf.pdf) · [SVG](ecdf.svg) · [PNG](ecdf.png) · [参数](ecdf.json) |
| 等宽直方图 | [历史数据统计](../samples/hist.csv) | [PDF](hist.pdf) · [SVG](hist.svg) · [PNG](hist.png) · [参数](hist.json) |
| 矩阵热图 | [历史数据统计](../samples/heatmap.csv) | [PDF](heatmap.pdf) · [SVG](heatmap.svg) · [PNG](heatmap.png) · [参数](heatmap.json) |
| 六边形密度 | [历史观测](../samples/hexbin.csv) | [PDF](hexbin.pdf) · [SVG](hexbin.svg) · [PNG](hexbin.png) · [参数](hexbin.json) |
| 观测与预测 | [历史数据回测](../samples/parity.csv) | [PDF](parity.pdf) · [SVG](parity.svg) · [PNG](parity.png) · [参数](parity.json) |
| 残差诊断 | [历史数据回测](../samples/residual.csv) | [PDF](residual.pdf) · [SVG](residual.svg) · [PNG](residual.png) · [参数](residual.json) |
| 概率校准 | [模拟实验](../samples/calibration.csv) | [PDF](calibration.pdf) · [SVG](calibration.svg) · [PNG](calibration.png) · [参数](calibration.json) |
| 双目标前沿 | [模拟实验](../samples/pareto.csv) | [PDF](pareto.pdf) · [SVG](pareto.svg) · [PNG](pareto.png) · [参数](pareto.json) |
| 单因素敏感性 | [模拟实验](../samples/tornado.csv) | [PDF](tornado.pdf) · [SVG](tornado.svg) · [PNG](tornado.png) · [参数](tornado.json) |
| 平面路线 | [模拟实验](../samples/route.csv) | [PDF](route.pdf) · [SVG](route.svg) · [PNG](route.png) · [参数](route.json) |
| 分支流程图 | [示意流程](../samples/flow.csv) | [PDF](flow.pdf) · [SVG](flow.svg) · [PNG](flow.png) · [参数](flow.json) |
| 两列流量图 | [模拟实验](../samples/sankey.csv) | [PDF](sankey.pdf) · [SVG](sankey.svg) · [PNG](sankey.png) · [参数](sankey.json) |

## 从项目根目录复核

~~~powershell
.\.venv\Scripts\python.exe -X utf8 -m figures.audit figures/qa/flow.json --csv figures/samples/flow.csv --width-mm 160
~~~

还可比较 [同一流程的绿色版](flow-terrain.pdf)、[区间演示](life-percentiles.pdf) 和由模型模板直接生成的 [电量情景曲线](illustrative-energy.pdf) 及其 [模拟数据](illustrative-energy.csv)。三者用于不同的调用方式演练，见 [使用指南](../guide.md) 和 [数据来源](../sources/attribution.md)。
