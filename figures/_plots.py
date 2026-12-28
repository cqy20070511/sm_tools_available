"""Quantitative chart templates. The values are always derived from the selected columns."""
import inspect
import numpy as np
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.ticker as mt
from matplotlib.colors import LinearSegmentedColormap

from ._diagrams import flow, sankey
from ._shared import (LINES, MARKERS, axis_labels, check_labels, legend, mix, pretty, unique,
                      units, wider_height, wrap)


def _groups(df):
    if "group" not in df:
        return [("", df)]
    if df["group"].nunique() > len(MARKERS):
        raise ValueError("分组过多，请拆成多幅图，每幅最多 6 组。")
    parts = list(df.groupby("group", sort=False))
    check_labels([s for s, d in parts], width=28)
    return parts


def _markers(ax, x, y, i, color, name, theme, dense=False):
    ax.scatter(x, y, s=10 if dense else 23, color=color, marker=MARKERS[i],
               edgecolor="none" if dense else theme["bg"], lw=0 if dense else .48,
               alpha=.48 if dense else .83, label=name, zorder=3, rasterized=dense)


def _series(ax, df, chart, theme, meta):
    cols = meta["mapping"]
    groups = _groups(df)
    labels = [name for name, d in groups if name]
    palette = theme["palette"]
    if len(df) > 5000 and chart in ("scatter", "parity", "residual"):
        meta["warnings"].append("点数超过 5,000。为控制文件大小，矢量图中的散点层按指定 DPI 栅格化。")
    if chart in ("line", "band"):
        unique(df, ["group", "x"] if labels else ["x"], "同一系列的横轴有重复，请先聚合或分组。")
        if chart == "band":
            if (df.low > df.high).any() or (df.low > df.y).any() or (df.high < df.y).any():
                raise ValueError("区间带需要下界 ≤ 中心值 ≤ 上界。请检查列次序及区间定义。")
            if len(groups) > 3:
                raise ValueError("区间带重叠会遮挡，请控制在 3 组以内。")
            meta["band"] = "Bounds supplied by user. No distribution assumed."
        dates = pd.api.types.is_datetime64_any_dtype(df.x)
        if dates:
            locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
            ax.xaxis.set_major_locator(locator)
            ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        elif (df.x % 1 == 0).all():
            xs = np.sort(df.x.unique())
            if len(xs) > 8 and np.diff(xs).min() == np.diff(xs).max():
                stride = int(np.ceil((len(xs) - 1) / 6))
                if (len(xs) - 1) % stride:
                    ticks = np.r_[xs[0], xs[::-stride][::-1]]
                    if np.diff(ticks)[0] < .10 * np.ptp(xs):
                        ticks = np.delete(ticks, 1)
                else:
                    ticks = xs[::stride]
                ax.set_xticks(ticks)
            elif 2 <= len(xs) <= 8 and np.diff(xs).min() >= np.ptp(xs) * .09:
                ax.set_xticks(xs)
            else:
                ax.xaxis.set_major_locator(mt.MaxNLocator(nbins=7, integer=True))
        ax.margins(x=.034, y=.12)
        for i, (name, part) in enumerate(groups):
            d = part.sort_values("x")
            if len(d) < 2:
                raise ValueError("折线或区间带的每个系列至少需要 2 个不同横坐标。")
            x = d.x.to_numpy()
            c = palette[i]
            if chart == "band":
                ax.fill_between(x, d.low.to_numpy(), d.high.to_numpy(), color=c, alpha=.18, lw=0)
                for bound in ("low", "high"):
                    ax.plot(x, d[bound], color=c, alpha=.55, lw=.8)
            ax.plot(x, d.y, label=name, color=c, lw=1.7, ls=LINES[i],
                    marker=MARKERS[i] if len(d) <= 32 else None, ms=4.6,
                    mec=theme["bg"], mew=.6)
        axis_labels(ax, meta, cols["x"], cols["y"])
    elif chart == "ecdf":
        ax.set_ylim(-.025, 1.035)
        ax.yaxis.set_major_formatter(mt.PercentFormatter(xmax=1, decimals=0))
        lo, hi = df.y.min(), df.y.max()
        space = (hi - lo or max(1, abs(hi))) * .04
        for i, (name, d) in enumerate(groups):
            v, n = np.unique(d.y, return_counts=True)
            x = np.r_[lo - space, v, hi + space]
            y = np.r_[0., np.cumsum(n) / len(d), 1.]
            ax.step(x, y, where="post", color=palette[i], label=name, ls=LINES[i], lw=1.65)
        ax.set_xlim(lo - space, hi + space)
        meta["ecdf"] = {name: {"n": len(d), "median": float(d.y.median())} for name, d in groups}
        axis_labels(ax, meta, cols["y"], "Cumulative share")
    elif chart == "route":
        unique(df, ["group", "step"] if labels else ["step"], "同一路线有重复的访问序号。")
        for i, (name, part) in enumerate(groups):
            d = part.sort_values("step")
            if len(d) < 2:
                raise ValueError("每条路线至少需要两个位置。")
            x, y = d.x.to_numpy(), d.y.to_numpy()
            c = palette[i]
            ax.plot(x, y, color=c, lw=1.6, label=name, ls=LINES[i], marker="o", ms=4.8,
                    mec=theme["bg"], mew=.5)
            ax.scatter(x[-1], y[-1], marker="D", c=c, s=47, zorder=5, ec=theme["bg"], lw=.6)
            ax.scatter(x[0], y[0], marker="s", c=theme["ink"], s=61, zorder=6,
                       ec=theme["bg"], lw=.75)
            meta.setdefault("route", {})[name] = {
                "ordered_rows": len(d), "polyline_length": float(np.hypot(np.diff(x), np.diff(y)).sum()),
                "closed": bool(x[0] == x[-1] and y[0] == y[-1])}
        for marker, label in [("s", "Start"), ("D", "Finish")]:
            ax.plot([], [], marker=marker, color=theme["ink"], ls="", ms=5, label=label)
            labels.append(label)
        ax.set_aspect("equal", adjustable="datalim")
        ax.margins(.11)
        ax.grid(axis="x")
        axis_labels(ax, meta, cols["x"], cols["y"])
    elif chart == "scatter":
        for i, (name, d) in enumerate(groups):
            _markers(ax, d.x, d.y, i, palette[i], name, theme, len(df) > 5000)
        ax.margins(x=.065, y=.10)
        axis_labels(ax, meta, cols["x"], cols["y"])
    else:
        err = df.actual - df.pred
        meta["metrics"] = {"MAE": float(err.abs().mean()), "RMSE": float(np.sqrt((err**2).mean())),
                           "mean_observed_minus_predicted": float(err.mean()), "n": len(err)}
        if chart == "parity":
            lo = min(df.actual.min(), df.pred.min())
            hi = max(df.actual.max(), df.pred.max())
            margin = (hi - lo or max(abs(lo), 1)) * .065
            values = [lo - margin, hi + margin]
            ax.plot(values, values, ls="--", color=theme["mute"], lw=1)
            ax.set(xlim=values, ylim=values)
            ax.set_aspect("equal", adjustable="box")
            ax.grid(axis="x")
            ax.figure.set_figheight(5.6)
            axis_labels(ax, meta, cols["actual"], cols["pred"])
        else:
            ax.axhline(0, ls="--", color=theme["ink"], lw=1)
            ax.margins(x=.065, y=.10)
            axis_labels(ax, meta, cols["pred"], "Observed − predicted")
        for i, (name, d) in enumerate(groups):
            x, y = (d.actual, d.pred) if chart == "parity" else (d.pred, d.actual - d.pred)
            _markers(ax, x, y, i, palette[i], name, theme, len(df) > 5000)
    legend(ax, labels, width=52 if chart == "parity" else 77,
           ncols=3 if chart == "parity" else 6)


def _horizontal(ax, df, chart, theme, meta):
    cols = meta["mapping"]
    c, c2 = theme["palette"][:2]
    if chart == "box":
        labels = list(df.group.unique())
        data = [df.y[df.group == k].to_numpy() for k in labels]
    else:
        unique(df, ["label"], "标签重复。请先按类别汇总，或改用箱线图。")
        if chart in ("paired", "tornado"):
            a, b = ("a", "b") if chart == "paired" else ("low", "high")
            delta = df[b] - df[a]
            d = df.assign(delta=delta if chart == "paired" else delta.abs()).sort_values("delta",
                                                                                         kind="stable")
        else:
            d = df.sort_values("y", kind="stable")
        labels = d.label.to_list()
    check_labels(labels, width=31, count=20)
    wider_height(ax.figure, len(labels), .44 if chart == "box" else .34)
    y = np.arange(len(labels))
    ax.grid(False, axis="y")
    ax.grid(axis="x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    if chart == "bar":
        values = d.y.to_numpy()
        fills = [c if v >= 0 else c2 for v in values]
        ax.barh(y, values, color=fills, height=.61)
        ax.axvline(0, color=theme["mute"], lw=.8)
        for yi, v in zip(y, values):
            ax.annotate(pretty(v), (v, yi), xytext=(4 if v >= 0 else -4, 0), textcoords="offset points",
                        va="center", ha="left" if v >= 0 else "right", fontsize=8.2, color=theme["ink"])
        ax.margins(x=.24)
    elif chart == "interval":
        if ((d.low > d.y) | (d.high < d.y)).any():
            raise ValueError("点须落在给定区间内，请检查上下界定义。")
        if d.low.min() < 0 < d.high.max():
            ax.axvline(0, color=theme["mute"], ls="--", lw=.8)
        ax.hlines(y, d.low, d.high, color=c, lw=2.1, alpha=.85)
        ax.scatter(d.low, y, marker="|", color=c, s=60, lw=1)
        ax.scatter(d.high, y, marker="|", color=c, s=60, lw=1)
        ax.scatter(d.y, y, s=59, color=c, edgecolor=theme["bg"], lw=1.2, zorder=4)
        ax.margins(x=.10)
    elif chart in ("paired", "tornado"):
        if chart == "tornado":
            ax.axvline(0, color=theme["mute"], ls="--", lw=.9)
        names = ["Low input", "High input"] if chart == "tornado" else [cols[a], cols[b]]
        check_labels(names, width=34)
        thickness = 7 if chart == "tornado" else 1.7
        ax.hlines(y, d[a], d[b], color=mix(theme["bg"], theme["mute"], .4), lw=thickness)
        for i, (key, col, marker) in enumerate([(a, c, "o"), (b, c2, "D")]):
            ax.scatter(d[key], y, color=col, marker=marker, s=54 if i == 0 else 32, label=names[i],
                       edgecolor=theme["bg"], lw=.7, zorder=4)
        legend(ax, names)
        ax.margins(x=.10)
        meta["differences"] = {k: float(v) for k, v in zip(d.label, d[b] - d[a])}
    else:
        rng = np.random.default_rng(1407)
        horizontal = {"orientation": "horizontal"} if "orientation" in inspect.signature(ax.boxplot).parameters else {"vert": False}
        ax.boxplot(data, positions=y, **horizontal, widths=.47, showfliers=False,
                   patch_artist=True, manage_ticks=False, boxprops=dict(facecolor=mix(theme["bg"], c, .16),
                                                                       edgecolor=c, lw=1.1),
                   medianprops=dict(color=theme["ink"], lw=1.7),
                   capprops=dict(color=c, lw=1), whiskerprops=dict(color=c, lw=1))
        for i, x in enumerate(data):
            ax.scatter(x, i + rng.uniform(-.17, .17, len(x)), marker="o", color=c, alpha=.61,
                       s=16 if len(x) < 100 else 6, edgecolor=theme["bg"] if len(x) < 100 else "none",
                       lw=.4, zorder=2.1, rasterized=len(df) > 5000)
        meta["box"] = {k: {"n": len(v), "q25_median_q75": np.quantile(v, [.25, .5, .75]).tolist()}
                       for k, v in zip(labels, data)}
        if len(df) > 5000:
            meta["warnings"].append("超过 5,000 个观测，散点层按指定 DPI 栅格化。")
        if any(len(v) < 5 for v in data):
            meta["warnings"].append("至少一组少于 5 个观测，优先核对原始点。")
    ax.set_yticks(y, [wrap(s, 23) for s in labels])
    ax.set_ylim(-.62, len(labels) - .38)
    axis_labels(ax, meta, cols.get("y", "Change from baseline" if chart == "tornado" else "Value"), "")


def _heatmap(ax, df, chart, theme, meta):
    unique(df, ["x", "y"], "同一个格子有多个取值，请先汇总或选择其他分组。")
    xs, ys = list(df.x.unique()), list(df.y.unique())
    check_labels(xs, width=16, count=20)
    check_labels(ys, width=25, count=20)
    values = df.pivot(index="y", columns="x", values="z").reindex(index=ys, columns=xs).to_numpy()
    wider_height(ax.figure, len(ys), .37)
    ax.grid(False)
    if np.nanmin(values) < 0 < np.nanmax(values):
        top = np.nanmax(np.abs(values))
        if theme["id"] == "mono":
            cmap = "Greys"
        else:
            cmap = LinearSegmentedColormap.from_list("centered", [theme["palette"][1], theme["bg"],
                                                                 theme["palette"][0]])
        options = dict(cmap=cmap, vmin=-top, vmax=top)
        meta["scale"] = "symmetric around 0"
    else:
        options = dict(cmap=theme["seq"])
        meta["scale"] = "sequential"
    obj = ax.pcolormesh(np.arange(len(xs)+1)-.5, np.arange(len(ys)+1)-.5,
                        values, edgecolors=theme["bg"], linewidth=1, **options)
    ax.invert_yaxis()
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks(np.arange(len(xs)), xs)
    if len(xs) > 9 or max(units(s) for s in xs) * len(xs) > 58:
        ax.tick_params(axis="x", rotation=90, labelsize=7.8)
    ax.set_yticks(np.arange(len(ys)), ys)
    ax.tick_params(axis="both", length=0)
    meta["missing_cells"] = int(np.isnan(values).sum())
    if meta["missing_cells"]:
        meta["warnings"].append("缺格以 × 表示，未填零。")
    for (i, j), value in np.ndenumerate(values):
        if np.isnan(value):
            ax.text(j, i, "×", color=theme["mute"], ha="center", va="center", fontsize=9)
        elif len(xs) <= 9 and len(ys) <= 15:
            color = np.array(obj.cmap(obj.norm(value))[:3])
            linear = np.where(color <= .04045, color/12.92, ((color+.055)/1.055)**2.4)
            ink = "#111111" if linear @ [.2126, .7152, .0722] > .19 else "#ffffff"
            label = f"{value:.1f}" if 1 < abs(value) < 1000 and value % 1 else pretty(value)
            if units(label) * len(xs) <= 50:
                ax.text(j, i, label, color=ink, ha="center", va="center", fontsize=8.2)
    bar = ax.figure.colorbar(obj, ax=ax, shrink=.88, pad=.04, aspect=28)
    bar.outline.set_visible(False)
    bar.set_label(wrap(meta["mapping"]["z"], 21), fontsize=8.5)
    axis_labels(ax, meta, meta["mapping"]["x"], "")


def _pareto(ax, df, chart, theme, meta):
    d = df.sort_values(["x", "y"], kind="stable")
    best = d.y.cummin().shift(fill_value=np.inf)
    frontier = d.loc[d.y < best, ["x", "y"]]
    pairs = set(frontier.itertuples(index=False, name=None))
    mask = np.array([p in pairs for p in d[["x", "y"]].itertuples(index=False, name=None)])
    dominated = d.loc[~mask]
    names = ["Dominated", "Non-dominated"]
    if len(dominated):
        ax.scatter(dominated.x, dominated.y, color=theme["mute"], marker="o", alpha=.45, s=15,
                   edgecolor="none", label=names[0], rasterized=len(df) > 5000)
    ax.scatter(frontier.x, frontier.y, color=theme["palette"][0], marker="D", s=39, label=names[1],
               edgecolor=theme["bg"], lw=.8, zorder=4, rasterized=len(df) > 5000)
    ax.margins(.09)
    legend(ax, names)
    meta["pareto"] = {"minimize": ["x", "y"], "frontier_unique": len(frontier),
                       "non_dominated_rows": int(mask.sum()), "zero_based_rows": sorted(d.index[mask].tolist())}
    if len(df) > 5000:
        meta["warnings"].append("超过 5,000 个方案，散点层已按指定 DPI 栅格化。")
    axis_labels(ax, meta, meta["mapping"]["x"] + " (minimize)", meta["mapping"]["y"] + " (minimize)")


def _calibration(ax, df, chart, theme, meta):
    if not df.prob.between(0, 1).all() or not df.actual.isin([0, 1]).all():
        raise ValueError("请使用 0 到 1 之间的概率，实际结果必须是 0 或 1。")
    bins = np.minimum((df.prob * 10).astype(int), 9)
    table = df.groupby(bins).agg(pred=("prob", "mean"), rate=("actual", "mean"), n=("prob", "size"))
    meta["calibration"] = table.rename_axis("bin_index").reset_index().to_dict(orient="records")
    meta["brier"] = float(((df.prob - df.actual)**2).mean())
    ax.plot([0, 1], [0, 1], ls="--", color=theme["mute"], lw=1.05, label="Ideal")
    ax.scatter(table.pred, table.rate, color=theme["palette"][0], s=47, edgecolor=theme["bg"], lw=.8,
               label="Observed (n per bin)", zorder=3)
    for row in table.itertuples():
        lower = (row.rate < row.pred and row.rate > .08) or row.rate > .95
        ax.annotate(str(row.n), (row.pred, row.rate), xytext=(0, -13 if lower else 7),
                    textcoords="offset points", ha="center", fontsize=7.6, color=theme["ink"],
                    bbox=dict(facecolor=theme["bg"], edgecolor="none", pad=.35))
    ax.set(xlim=(-.025, 1.025), ylim=(-.03, 1.03))
    ax.set_aspect("equal", adjustable="box")
    ax.figure.set_figheight(5.5)
    ax.grid(axis="x")
    legend(ax, ["Ideal", "Observed (n per bin)"], width=56)
    axis_labels(ax, meta, "Mean predicted probability", "Observed frequency")


def draw(fig, df, chart, theme, meta):
    ax = fig.add_subplot(111)
    ax.grid(axis="y")
    ax.ticklabel_format(style="sci", scilimits=(-3,5), useOffset=False)
    if chart in {"line", "band", "scatter", "ecdf", "parity", "residual", "route"}:
        _series(ax, df, chart, theme, meta)
    elif chart in {"bar", "interval", "paired", "tornado", "box"}:
        _horizontal(ax, df, chart, theme, meta)
    elif chart == "heatmap":
        _heatmap(ax, df, chart, theme, meta)
    elif chart == "hexbin":
        bins = min(45, max(8, int(np.sqrt(len(df)) / 1.8)))
        obj = ax.hexbin(df.x, df.y, gridsize=bins, mincnt=1, cmap=theme["seq"], lw=.15,
                        edgecolors=mix(theme["bg"], theme["mute"], .33))
        bar = fig.colorbar(obj, ax=ax, shrink=.88, pad=.035, aspect=28)
        bar.locator = mt.MaxNLocator(integer=True)
        bar.update_ticks()
        bar.outline.set_visible(False)
        bar.set_label("Count")
        meta["hexbin"] = {"gridsize": bins, "total": int(obj.get_array().sum())}
        axis_labels(ax, meta, meta["mapping"]["x"], meta["mapping"]["y"])
    elif chart == "hist":
        edges = np.histogram_bin_edges(df.y, bins="sturges")
        if np.any(np.diff(edges) <= 0):
            raise ValueError("直方图横轴精度不足，请先平移或缩放数据。")
        hist, bins, _ = ax.hist(df.y, bins=edges, color=theme["palette"][0],
                                edgecolor=theme["bg"], lw=.9)
        ax.yaxis.set_major_locator(mt.MaxNLocator(integer=True))
        meta["histogram"] = {"edges": bins.tolist(), "counts": hist.astype(int).tolist(),
                             "rule": "Sturges"}
        axis_labels(ax, meta, meta["mapping"]["y"], "Count")
    elif chart == "calibration":
        _calibration(ax, df, chart, theme, meta)
    elif chart == "pareto":
        _pareto(ax, df, chart, theme, meta)
    elif chart == "flow":
        flow(ax, df, theme, meta)
    elif chart == "sankey":
        sankey(ax, df, theme, meta)
    else:
        raise ValueError("当前图型尚未配置。")
