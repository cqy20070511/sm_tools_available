"""Small directed workflows and two-stage weighted flow diagrams, without Graphviz binaries."""
from collections import defaultdict

import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path

from ._shared import check_labels, mix, pretty, unique, wider_height, wrap


def _layer(nodes, edges):
    parents, children = defaultdict(list), defaultdict(list)
    for src, dest in edges:
        children[src].append(dest)
        parents[dest].append(src)
    rank = {}
    while len(rank) < len(nodes):
        progress = [n for n in nodes if n not in rank and all(k in rank for k in parents[n])]
        if not progress:
            raise ValueError("检测到闭环或自环。此图型只处理有向无环流程，反馈边可改用 Mermaid 或 Graphviz。")
        for n in progress:
            rank[n] = max((rank[k] + 1 for k in parents[n]), default=0)
    rows = [[] for _ in range(max(rank.values()) + 1)]
    for n in nodes:
        rows[rank[n]].append(n)
    paths = []
    prevs, nexts = defaultdict(list), defaultdict(list)
    for i, (a, b) in enumerate(edges):
        path = [a]
        for j in range(rank[a]+1, rank[b]):
            waypoint = (i, j)
            rows[j].append(waypoint)
            path.append(waypoint)
        path.append(b)
        for u, v in zip(path, path[1:]):
            prevs[v].append(u)
            nexts[u].append(v)
        paths.append(path)
    if max(map(len, rows)) > 4 or len(rows) > 10:
        raise ValueError("一层最多 4 个节点或跨层通道，最多 10 层。请拆分流程或用 Graphviz。")
    if any(len(inc) > 4 for inc in [*parents.values(), *children.values()]):
        raise ValueError("单一节点的分支太多，请先合并相近步骤。")
    # Alternating barycentric sweeps reduce crossings without changing dependencies.
    for it in range(4):
        seq = rows if it % 2 == 0 else rows[::-1]
        adj = prevs if it % 2 == 0 else nexts
        for before, after in zip(seq, seq[1:]):
            order = {n: (i + .5) / len(before) for i, n in enumerate(before)}
            centroids = {n: np.mean([order[m] for m in adj[n]]) if adj[n] else (i + .5) / len(after)
                         for i, n in enumerate(after)}
            after.sort(key=centroids.get)
    return rows, paths, parents, children


def flow(ax, df, theme, meta):
    unique(df, ["source", "target"], "流程图中有重复的有向边。")
    edges = list(df[["source", "target"]].itertuples(index=False, name=None))
    labels = list(dict.fromkeys(item for pair in edges for item in pair))
    check_labels(labels, width=34, count=18)
    rows, paths, parents, children = _layer(labels, edges)
    n, maxcols = len(rows), max(map(len, rows))
    ax.figure.set_size_inches(7.3 if maxcols < 4 else 8.6, max(3.3, n * 1.04 + .95))
    width = {1: .53, 2: .385, 3: .291, 4: .223}
    xys = {node: ((i+.5) / len(row), n-1-level) for level, row in enumerate(rows)
           for i, node in enumerate(row)}
    ax.set(xlim=(0, 1), ylim=(-.42, n-.58))
    ax.set_axis_off()
    h = .58
    first, _, third = theme["palette"][:3]
    widths = {v: width[len(row)] for row in rows for v in row}
    def anchor(node, neighbors, edge_index, near):
        indices = [i for i, p in enumerate(paths) if p[neighbors] == node]
        indices.sort(key=lambda i: xys[paths[i][near]][0])
        rel = (indices.index(edge_index)+.5)/len(indices) - .5
        return xys[node][0] + rel * widths[node] * .72
    for i, path in enumerate(paths):
        src, dest = path[0], path[-1]
        points = [xys[q] for q in path]
        points[0] = (anchor(src, 0, i, 1), points[0][1]-h/2)
        points[-1] = (anchor(dest, -1, i, -2), points[-1][1]+h/2+.025)
        coords, codes = [points[0]], [Path.MOVETO]
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            ym = (y1+y2)/2
            coords.extend([(x1, ym), (x2, ym), (x2, y2)])
            codes.extend([Path.CURVE4] * 3)
        ax.add_patch(FancyArrowPatch(path=Path(coords, codes), arrowstyle="-|>",
                                     mutation_scale=11, color=theme["mute"], lw=1.1, zorder=1))
    for row in rows:
        w = width[len(row)]
        max_units = {1: 33, 2: 24, 3: 19, 4: 15}[len(row)]
        for node in row:
            if not isinstance(node, str):
                continue
            text = wrap(node, max_units)
            if len(text.splitlines()) > 2:
                raise ValueError(f"节点“{node}”过长，请缩短为两行以内。")
            x, y = xys[node]
            start, finish = not parents[node], not children[node]
            accent = first if start else (third if finish else theme["mute"])
            face = mix(theme["bg"], accent, .14 if start or finish else .045)
            patch = FancyBboxPatch((x-w/2, y-h/2), w, h,
                                   boxstyle="round,pad=0.001,rounding_size=0.017",
                                   ec=accent, fc=face, lw=1.1 if start or finish else .82, zorder=2)
            ax.add_patch(patch)
            if start or finish:
                ax.plot([x-w/2+.003, x-w/2+.003], [y-h*.39, y+h*.39], color=accent,
                        lw=2.3, solid_capstyle="round", zorder=3)
            ax.text(x, y, text, ha="center", va="center", fontsize=9,
                    weight="bold" if start or finish else "normal",
                    color=theme["ink"], linespacing=1.2, zorder=4)
    meta["flow"] = {"edges": len(edges), "nodes": len(labels), "layers": [
        [v for v in row if isinstance(v, str)] for row in rows]}
    if meta["xlabel"] or meta["ylabel"]:
        meta["warnings"].append("流程图没有坐标轴，已忽略坐标轴标题。")


def sankey(ax, df, theme, meta):
    if (df.weight < 0).any() or not df.weight.sum() > 0:
        raise ValueError("流量必须为非负数，且合计大于零。")
    d = df.loc[df.weight > 0]
    src = d.groupby("source", sort=False).weight.sum()
    dst = d.groupby("target", sort=False).weight.sum()
    check_labels(src.index, width=18, count=6)
    check_labels(dst.index, width=18, count=8)
    pairs = d.groupby(["source", "target"], sort=False).weight.sum()
    total = float(src.sum())
    if not np.isclose(total, dst.sum()):
        raise ValueError("左右合计不一致，请检查输入精度。")
    m = max(len(src), len(dst))
    wider_height(ax.figure, m, .70, 1.0)
    ax.set_axis_off()
    ax.set(xlim=(-.03, 1.03), ylim=(-.045, 1.04))
    delta = .075 * (m - 1)
    occupied = 1 - delta
    if min(src.min(), dst.min()) / total * occupied < .04:
        raise ValueError("至少一个节点太小，标签可能重叠。请合并小类别或改用汇总表。")
    palette = theme["palette"]

    def draw_nodes(series, left):
        gap = delta / (len(series)-1) if len(series) > 1 else 0
        bottom = (delta/2 if len(series) == 1 else 0)
        tops = {}
        for i, (name, value) in enumerate(series.items()):
            height = float(value) / total * occupied
            top = 1 - bottom
            tops[name] = top
            color = palette[i] if left else theme["mute"]
            x = .215 if left else .765
            ax.add_patch(Rectangle((x, top-height), .02, height, color=color, lw=0, zorder=4))
            tx, ha = (x-.021, "right") if left else (x+.041, "left")
            ax.text(tx, top-height/2, f"{wrap(name, 14)}\n{pretty(value)}",
                    va="center", ha=ha, color=theme["ink"], fontsize=8.6, linespacing=1.3)
            bottom += height + gap
        return tops

    a, b = draw_nodes(src, True), draw_nodes(dst, False)
    for i, s in enumerate(src.index):
        for t in dst.index:
            amount = pairs.get((s, t), 0.)
            if amount == 0:
                continue
            h = amount/total * occupied
            x1, x2, left_mid, right_mid = .235, .765, .457, .543
            y1, y2 = a[s], b[t]
            pts = [(x1, y1), (left_mid, y1), (right_mid, y2), (x2, y2),
                   (x2, y2-h), (right_mid, y2-h), (left_mid, y1-h), (x1, y1-h), (x1, y1)]
            codes = [Path.MOVETO] + [Path.CURVE4]*3 + [Path.LINETO] + [Path.CURVE4]*3 + [Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(pts, codes), fc=palette[i], ec=palette[i], lw=.28,
                                   alpha=.43, zorder=2))
            a[s] -= h
            b[t] -= h
    meta["sankey"] = {"total": total, "by_source": src.to_dict(), "by_target": dst.to_dict(),
                      "unique_links": len(pairs), "zero_weight_rows": len(df) - len(d)}
    if meta["xlabel"] or meta["ylabel"]:
        meta["warnings"].append("流量图没有坐标轴，已忽略坐标轴标题。")
