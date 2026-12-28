"""Input validation, export and reproducibility metadata for MCM figures."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import threading
import warnings
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import fontManager
from matplotlib.text import Text
from matplotlib.ticker import MaxNLocator, ScalarFormatter

from ._plots import draw
from ._shared import balanced, legend, wrap

BASE = Path(__file__).resolve().parent
CATALOG = json.loads((BASE / "catalog.json").read_text(encoding="utf-8"))
CHARTS = {c["id"]: c for c in CATALOG["charts"]}
STYLES = {s["id"]: s for s in CATALOG["styles"]}
CJK = next((f for f in ("Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC", "SimHei",
                         "WenQuanYi Zen Hei", "Source Han Sans SC", "Arial Unicode MS")
            if f in {i.name for i in fontManager.ttflist}), None)
_lock = threading.RLock()
_LIMIT = 250_000


def _safe(value, n=250):
    if not isinstance(value, str) or len(value) > n:
        raise ValueError(f"标签须为文字，长度不超过 {n}。")
    if re.search(r"[\x00-\x08\x0b-\x1f\x7f]", value):
        raise ValueError("字段中含控制字符，请先清理换行、制表符等。")
    return value.strip()


def _read(path, chart, mapping):
    if path.stat().st_size > 40 * 1024 * 1024:
        raise ValueError("文件超过 40 MiB，请先汇总或分批处理。")
    raw = path.read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        encoding = "utf-16"
    else:
        try:
            raw.decode("utf-8-sig")
            encoding = "utf-8-sig"
        except UnicodeDecodeError:
            encoding = "gb18030"
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError as err:
        raise ValueError("无法解码，请将文件另存为带表头的 UTF-8 CSV。") from err
    if "\x00" in text:
        raise ValueError("疑似二进制文件，请另存为带表头的 UTF-8 CSV。")
    sample = text.split("\n", 1)[0]
    try:
        delim = csv.Sniffer().sniff(sample, delimiters=",;\t").delimiter
    except csv.Error:
        delim = ","
    try:
        reader = csv.reader(io.StringIO(text, newline=""), delimiter=delim, strict=True)
        head = [_safe(h, 150) for h in next(reader, [])]
        if not head or not all(head) or len(head) != len(set(head)):
            raise ValueError("列名缺失或重名，请检查表头。")
        if len(head) > 1000:
            raise ValueError("列数超过 1,000，请先筛选所需列。")
        if mapping is not None and not isinstance(mapping, dict):
            raise ValueError("mapping 需要形如 {'x':'year','y':'value'} 的字典。")
        spec = {field["key"]: field for field in chart["fields"]}
        if set(mapping or {}) - set(spec):
            raise ValueError("当前图型只支持这些映射键：" + ", ".join(spec))
        chosen = {}
        for key, desc in spec.items():
            col = (mapping or {}).get(key)
            if col is None and (mapping is None or desc["required"]):
                col = next((v for v in (key, chart["mapping"][key]) if v in head), None)
            if col is None or col == "":
                if desc["required"]:
                    raise ValueError(f"缺少必需字段 {key}（{desc['label']}），请映射 CSV 列。")
                continue
            if not isinstance(col, str) or col.strip() not in head:
                raise ValueError(f"找不到所选字段 {col!r}，请检查表头。")
            chosen[key] = col.strip()
        if len(set(chosen.values())) != len(chosen):
            raise ValueError("两个角色选择了同一列，请检查字段映射。")
        idx = [head.index(c) for c in chosen.values()]
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(head):
                raise ValueError(f"第 {reader.line_num} 行列数与表头不一致。")
            vals = [row[j].strip() for j in idx]
            if not all(vals):
                empty = list(chosen.values())[vals.index("")]
                raise ValueError(f"第 {reader.line_num} 行的 {empty} 为空。请先处理缺失值，工具不会默认用零填补。")
            rows.append(vals)
            if len(rows) > _LIMIT:
                raise ValueError("超过 25 万行，请先汇总或分批处理。")
    except csv.Error as err:
        raise ValueError("CSV 解析失败，请检查引号和分隔符。") from err
    if not rows:
        raise ValueError("表中没有可绘制的数据。")
    df = pd.DataFrame.from_records(rows, columns=list(chosen))
    for key, col in chosen.items():
        typ = spec[key]["type"]
        if typ in ("number", "date"):
            numbers = pd.to_numeric(df[key], errors="coerce").to_numpy(dtype=float)
            if np.isfinite(numbers).all():
                if np.max(np.abs(numbers)) > 1e100:
                    raise ValueError(f"{col} 数量级过大，请先换单位。")
                df[key] = numbers
            elif typ == "date" and df[key].str.fullmatch(r"\d{4}-\d\d-\d\d").all():
                dates = pd.to_datetime(df[key], format="%Y-%m-%d", errors="coerce")
                if dates.isna().any():
                    raise ValueError(f"{col} 包含无效日期。")
                df[key] = dates
            else:
                hint = "有限数值或 YYYY-MM-DD 形式的日期" if typ == "date" else "有限数值"
                raise ValueError(f"{col} 需要{hint}，请检查空缺、单位和千分位符。")
        else:
            for value in df[key].unique():
                _safe(value, 48)
    info = dict(file=path.name, sha256=hashlib.sha256(raw).hexdigest(), encoding=encoding,
                delimiter=delim, rows=len(df), mapping=chosen, columns=head,
                ranges={k: [float(df[k].min()), float(df[k].max())] for k in chosen
                        if pd.api.types.is_numeric_dtype(df[k])})
    return df, info


def _theme(style, paper):
    config = {
        "font.family": [style["font"]] + ([CJK] if CJK else []),
        "font.size": 9, "axes.labelsize": 9.5, "axes.labelpad": 8,
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.linewidth": .65, "axes.edgecolor": style["mute"],
        "axes.facecolor": style["bg"], "figure.facecolor": style["bg"],
        "text.color": style["ink"], "axes.labelcolor": style["ink"],
        "xtick.color": style["mute"], "ytick.color": style["mute"],
        "grid.color": style["grid"], "grid.linewidth": .58, "axes.axisbelow": True,
        "xtick.major.size": 3, "ytick.major.size": 3,
        "xtick.major.pad": 5, "ytick.major.pad": 5,
        "legend.fontsize": 8.5, "legend.frameon": False,
        "svg.fonttype": "none", "svg.hashsalt": "mcm-figures-v1", "pdf.fonttype": 42,
        "text.usetex": False, "text.parse_math": False, "path.simplify": False,
        "axes.formatter.useoffset": False, "savefig.facecolor": style["bg"],
    }
    if paper:
        config.update({"font.size": 12.5, "xtick.labelsize": 12.5, "ytick.labelsize": 12.5,
                       "axes.labelsize": 12.5, "legend.fontsize": 12.5})
    return config


def _paper_layout(fig, chart):
    """Reserve width and use larger type at the source. The final placed size still matters."""
    fig.set_size_inches(6.20, max(5.1, fig.get_figheight() * 1.18))
    ax = fig.axes[0]
    if ax.get_legend():
        _, labels = ax.get_legend_handles_labels()
        ax.get_legend().remove()
        legend(ax, labels, width=49, ncols=3)
    if chart != "heatmap":
        ax.set_xlabel(wrap(ax.get_xlabel().replace("\n", " "), 42))
        ax.set_ylabel(wrap(ax.get_ylabel().replace("\n", " "), 34))
    for axis in fig.axes:
        if isinstance(axis.xaxis.get_major_formatter(), ScalarFormatter):
            if isinstance(axis.xaxis.get_major_locator(), MaxNLocator):
                axis.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=chart in {"line", "band"}
                                                       and axis.get_xlim()[1]-axis.get_xlim()[0] >= 4))
    for obj in fig.findobj(match=Text):
        if obj.get_fontsize() < 12.5:
            obj.set_fontsize(12.5)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for axis in fig.axes:
        for ticks in (axis.get_xticklabels(), axis.get_yticklabels()):
            boxes = [tick.get_window_extent(renderer) for tick in ticks if tick.get_visible()]
            if any(a.overlaps(b) for a, b in zip(boxes, boxes[1:])):
                raise ValueError("大字版刻度重叠，请缩短标签、减少类别或拆成多图。")
    return min(t.get_fontsize() for t in fig.findobj(match=Text) if t.get_text() and t.get_visible())


def render_chart(csv_path, out_dir, chart="line", style="journal", mapping=None, title="",
                 xlabel="", ylabel="", note="", stem="figure", *, dpi=300,
                 formats=("png", "svg", "pdf"), paper=False):
    """Render a local CSV and return absolute paths to all outputs, including metadata JSON.

    The 'mapping' keys and roles are defined in catalog.json. Optional fields are not inferred
    from the user's columns when a mapping dictionary is explicitly supplied.
    """
    if not isinstance(chart, str) or chart not in CHARTS:
        raise ValueError("未知图型，请查阅 figures/catalog.json。")
    if not isinstance(style, str) or style not in STYLES:
        raise ValueError("未知风格，请查阅 figures/catalog.json。")
    if (not isinstance(stem, str) or not re.fullmatch(r"[\w-][\w .-]{0,70}", stem)
            or stem.endswith((" ", ".")) or (hasattr(Path(stem), "is_reserved") and Path(stem).is_reserved())):
        raise ValueError("输出名称应为简短文件名，不能包含路径。")
    if not isinstance(dpi, int) or not 72 <= dpi <= 600:
        raise ValueError("请选用 72 到 600 之间的整数 DPI。")
    if not isinstance(formats, (list, tuple)) or not formats or not set(formats) <= {"png", "svg", "pdf"}:
        raise ValueError("formats 仅支持由 png、svg、pdf 构成的非空列表。")
    title, xlabel, ylabel, note = (_safe(title, 145), _safe(xlabel, 95), _safe(ylabel, 95), _safe(note, 350))
    path = Path(csv_path)
    if not path.is_file():
        raise ValueError("未找到 CSV 输入文件。")
    df, meta = _read(path, CHARTS[chart], mapping)
    theme = STYLES[style]
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    suffixes = dict.fromkeys([*formats, "meta"])
    paths = {k: out / f"{stem}.{k if k != 'meta' else 'json'}" for k in suffixes}
    if path.resolve() in {p.resolve() for p in paths.values()}:
        raise ValueError("输出不能覆盖输入数据。")
    meta.update(chart=chart, style=style, title=title, xlabel=xlabel, ylabel=ylabel, note=note,
                dpi=dpi, source_type="provided CSV", warnings=[], versions={
                    "numpy": np.__version__, "matplotlib": mpl.__version__, "pandas": pd.__version__})
    example = BASE.parent / CHARTS[chart]["sample"]
    if example.exists() and hashlib.sha256(example.read_bytes()).hexdigest() == meta["sha256"]:
        meta["source_type"] = CHARTS[chart]["source"]
        meta["source_notes"] = "figures/sources/attribution.md"
    with _lock, mpl.rc_context(_theme(theme, paper)), TemporaryDirectory(dir=out, prefix=".mcm-") as td:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", UserWarning)
            fig = Figure(figsize=(6.8, 4.35), layout="constrained")
            FigureCanvasAgg(fig)
            if title:
                fig.suptitle(balanced(title, 41 if paper else 54), x=.011, ha="left",
                             fontsize=15 if paper else 13.5, weight="bold",
                             linespacing=1.25)
            if note:
                fig.supxlabel(balanced(note, 57 if paper else 94), x=.011, ha="left",
                              fontsize=12.5 if paper else 8.1, color=theme["mute"],
                              linespacing=1.3)
            draw(fig, df, chart, theme, meta)
            if paper:
                point_size = _paper_layout(fig, chart)
                meta["paper"] = {"minimum_source_font_pt": float(point_size)}
            for fmt in dict.fromkeys(formats):
                extra = {"pdf": {"CreationDate": None, "ModDate": None},
                         "svg": {"Date": None}, "png": {}}[fmt]
                fig.savefig(Path(td) / paths[fmt].name, format=fmt, dpi=dpi,
                            metadata=extra, bbox_inches="tight", pad_inches=.12)
                if paper and fmt == "svg":
                    pt = float(ET.parse(Path(td) / paths[fmt].name).getroot().attrib["width"].removesuffix("pt"))
                    meta["paper"].update(width_pt=pt, min_width_mm_for_12pt=round(25.4 * pt / 72 * 12 / point_size, 2))
            fig.clear()
        reports = {str(x.message) for x in caught if issubclass(x.category, UserWarning)}
        if any("Glyph " in msg and "missing from font" in msg for msg in reports):
            raise ValueError("当前系统字体无法完整显示部分符号。请改用系统支持的字符或安装中文字体后重试。")
        if any("collapsed" in msg or "layout not applied" in msg for msg in reports):
            raise ValueError("画布容纳不下文字，请缩短标签或减少分组。")
        meta["warnings"].extend(sorted(reports))
        if paper:
            size = meta["paper"].get("min_width_mm_for_12pt")
            estimate = f"按 SVG 宽度估算，插入宽度至少 {size:.1f} mm。" if size else ""
            meta["warnings"].append(estimate + "请在最终排版的 PDF 中复核实际字号与文字间距。")
        meta["artifacts"] = {fmt: hashlib.sha256((Path(td) / paths[fmt].name).read_bytes()).hexdigest()
                             for fmt in formats}
        (Path(td) / paths["meta"].name).write_text(
            json.dumps(meta, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        for final in paths.values():
            (Path(td) / final.name).replace(final)
    return {k: str(v) for k, v in paths.items()}
