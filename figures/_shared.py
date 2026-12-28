"""Typography and common visual defaults for the data plots and diagrams."""
import unicodedata

import numpy as np
from matplotlib.colors import to_rgb

MARKERS = ("o", "s", "^", "D", "v", "P")
LINES = ("-", (0, (5, 2)), (0, (3, 1, 1, 1)), (0, (1, 1)),
         (0, (6, 2, 1, 2, 1, 2)), (0, (2, 2)))


def units(text):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def wrap(text, width):
    """Soft wrap at whitespace when possible, also handling CJK or long IDs."""
    lines = []
    for part in text.splitlines():
        line = ""
        for c in part.strip():
            if units(line + c) > width:
                last = line.rfind(" ")
                if last > width // 3 and c != " ":
                    lines.append(line[:last].rstrip())
                    line = line[last + 1:]
                else:
                    lines.append(line.rstrip())
                    line = ""
            if line or not c.isspace():
                line += c
        lines.append(line.rstrip())
    return "\n".join(lines)


def balanced(text, width):
    lines = wrap(text, width).splitlines()
    if len(lines) != 2 or "\n" in text or units(lines[1]) > .62 * width:
        return "\n".join(lines)
    splits = [i for i, char in enumerate(text) if char == " "] or list(range(1, len(text)))
    choices = [(text[:i].strip(), text[i:].strip()) for i in splits]
    valid = [v for v in choices if max(map(units, v)) <= width]
    if not valid:
        return "\n".join(lines)
    return "\n".join(min(valid, key=lambda v: abs(units(v[0]) - units(v[1]))))


def mix(a, b, fraction):
    return tuple(np.asarray(to_rgb(a)) * (1 - fraction) + np.asarray(to_rgb(b)) * fraction)


def pretty(value):
    if value == 0:
        return "0"
    if abs(value) < .01 or abs(value) >= 1e5:
        return f"{value:.2g}"
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def unique(df, keys, message):
    if df.duplicated(keys).any():
        raise ValueError(message)


def check_labels(labels, width=34, count=18):
    if len(labels) > count:
        raise ValueError(f"当前图型最多展示 {count} 个类别，请先分面或筛选。")
    if any(units(s) > width for s in labels):
        raise ValueError("类别标签过长，请先定义简短代号并在图注解释。")


def legend(ax, labels, width=77, ncols=6):
    if not labels:
        return
    n = min(ncols, max(1, width // (max(units(i) for i in labels) + 7)), len(labels))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.008), borderaxespad=0, borderpad=.2,
              ncol=n, handlelength=2.3, handletextpad=.55, columnspacing=1.35, labelspacing=.65)


def axis_labels(ax, meta, x, y):
    if meta["xlabel"] or x:
        ax.set_xlabel(wrap(meta["xlabel"] or x, 62))
    if meta["ylabel"] or y:
        ax.set_ylabel(wrap(meta["ylabel"] or y, 39))


def wider_height(fig, n, height=.36, base=1.8):
    fig.set_figheight(max(fig.get_figheight(), n * height + base))
