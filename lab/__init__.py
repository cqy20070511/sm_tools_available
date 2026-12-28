"""Reproducible checks on a single rectangular spreadsheet. No network access."""
from __future__ import annotations

import csv
import datetime as dt
import json
from pathlib import Path
import re

import pandas as pd

from ._read import inspect_table, load
from ._report import packet, report
from ._stats import profile, evaluate, leakage, time_checks, summarize_groups

__all__ = ["analyze", "inspect_table"]


def _categorical(frame, missing, col, default, notes):
    if not col:
        return None
    vals = frame[col]
    if missing[col].any():
        while (vals == default).any():
            default += "#"
        vals = vals.mask(missing[col], default)
        notes.append(f"{col} 中的缺失标签在分组中作为 {default} 单列。")
    return vals


def _safe(value):
    """Prevent spreadsheet applications interpreting user-supplied text as formulas."""
    if isinstance(value, str):
        if value.lstrip().startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")):
            if not re.fullmatch(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", value):
                return "'" + value
        return value
    if value is None or pd.isna(value):
        return ""
    return value


def _save_table(path, data, headers=()):
    with path.open("x", encoding="utf-8-sig", newline="") as handle:
        out = csv.writer(handle)
        if isinstance(data, pd.DataFrame):
            fields = list(data)
            rows = data.itertuples(index=False, name=None)
        else:
            fields = list(headers or dict.fromkeys(k for record in data for k in record))
            rows = ([record.get(k) for k in fields] for record in data)
        out.writerow([_safe(k) for k in fields])
        for vals in rows:
            out.writerow([_safe(x) for x in vals])


def _add_column(table, label, data):
    while label in table:
        label = "_" + label
    table.insert(0, label, data)
    return label


def _export(folder, tables, r):
    text = {"report.md": r["markdown"], "results_en.md": r["english"], "prompt.txt": r["prompt"]}
    location = Path(folder).expanduser().resolve()
    filenames = [*text, *tables, "results.json"]
    if any((location / file).exists() for file in filenames):
        location = location / dt.datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    location.mkdir(parents=True, exist_ok=True)
    r["files"] = [str(location / file) for file in filenames]
    # Keep the portable JSON independent of any workstation's path.
    text["results.json"] = json.dumps({**r, "files": filenames}, ensure_ascii=False,
                                     allow_nan=False, indent=2) + "\n"
    for filename, contents in text.items():
        with (location / filename).open("x", encoding="utf-8", newline="\n") as f:
            f.write(contents)
    for filename, (table, fields) in tables.items():
        _save_table(location / filename, table, fields)


def analyze(path, out_dir, group="", target="", actual="", predicted="", baseline="", time_col="",
            unit="", sheet=""):
    """Analyze one CSV, TSV or XLSX sheet. Use out_dir=None for an in-memory report."""
    frame, info, notes = load(path, sheet or "")
    roles = dict(group=group, target=target, actual=actual, predicted=predicted,
                 baseline=baseline, time_col=time_col, unit=unit)
    roles = {k: str(value or "").strip() for k, value in roles.items()}
    if len(roles["unit"]) > 64 or any(x in roles["unit"] for x in "\r\n"):
        raise ValueError("请使用不超过 64 个字符的单行单位。")
    for k, v in roles.items():
        if k != "unit" and v and v not in frame:
            raise ValueError(f"{k} 指定的列 {v} 不在表头中。请核对工作表与列名。")
    group, target, actual, predicted, baseline, time_col, unit = roles.values()
    if predicted and target and not actual:
        actual = roles["actual"] = target
        notes.append("未单独指定实测列，已将目标列作为实测列。")
    if predicted and not actual:
        raise ValueError("评价预测值需要实测列。")
    if baseline and not predicted:
        raise ValueError("指定基线时请同时选择实测和预测列。")
    paired = [v for v in (actual, predicted, baseline) if v]
    if len(paired) != len(set(paired)):
        raise ValueError("实测、预测和基线需要使用不同的列。")
    if time_col and group == time_col:
        raise ValueError("时间与分组列相同，请选择序列标识或留空分组。")
    if target and actual and target != actual and predicted and unit:
        notes.append("该单位同时用于目标和实测预测。请核实二者单位相同。")
    selected = {v for v in (target, actual, predicted, baseline) if v}
    missing, stats, numbers, flags = profile(frame, selected, notes)
    proportions = {d["column"] for d in stats if d["kind"] == "proportion"}
    if proportions & selected and unit in {"%", "％", "百分比", "百分数"}:
        raise ValueError("带 % 的数值已按比例解析。请将单位留空，避免 0.15 被误读为 0.15%。")
    if proportions & set(paired) and set(paired) - proportions:
        notes.append("实测、预测或基线中，部分列带有百分数标记。请核对未标记列是否也使用 0–1 比例。")
    if unit in {"%", "％", "百分比", "百分数"}:
        notes.append("单位仅作标注，未乘以 100。如 Excel 用小数存放比例，请先确认单位和数值。")
    duplicate = frame.duplicated(keep="first")
    if duplicate.any():
        notes.append(f"{int(duplicate.sum())} 行与先前记录完全相同。请按实验标识确认是否为重复测量。")
    groups = _categorical(frame, missing, group, "（缺失组）", notes)
    choices = {"split", "subset", "partition", "data_split", "数据划分", "数据集划分", "划分"}
    split_key = next((k for k in frame if k.casefold() in choices), "")
    split = _categorical(frame, missing, split_key, "（未划分）", notes)
    if split_key:
        notes.append(f"按 {split_key} 的标签核对切分。总体指标仍含所有可用行。")
    elif predicted:
        notes.append("未识别训练或测试划分标签。需另查预测的生成方法，不能默认独立测试。")
    targets = [target or actual] if target or actual else [k for k in numbers if k not in (group,time_col)]
    by_group = summarize_groups(groups, targets, numbers)
    if groups is not None and groups.nunique() > 1000:
        raise ValueError("分组超过 1,000 个，请核对分组变量。")
    suspects = leakage(frame, roles, numbers, notes)
    tables = {
        "profile.csv": (stats, ()),
        "flags.csv": (flags, ("source_row","column","flag","input","numeric_value")),
    }
    if by_group:
        tables["groups.csv"] = (by_group, ())
    if time_col:
        checks, blocks, records = time_checks(frame[time_col], missing[time_col], groups, split, notes)
        tables["time_diagnostics.csv"] = (records, ())
    else:
        checks, blocks = {}, None
    if predicted:
        score, errors, metrics = evaluate(numbers[actual], numbers[predicted], numbers.get(baseline),
                                           groups, blocks, split, notes)
        if time_col:
            _add_column(errors, "time_value", frame[time_col])
        _add_column(errors, "source_row", frame.index)
        tables["residuals.csv"] = (errors, ())
        tables["metrics.csv"] = (metrics, ())
    else:
        score, metrics = {}, []
    quality = dict(missing_cells=int(missing.to_numpy().sum()), duplicate_rows=int(duplicate.sum()),
                   invalid_numeric=sum(d["invalid_numeric"] or 0 for d in stats),
                   flagged_outliers=sum(d["outliers"] or 0 for d in stats))
    r = dict(source=info, columns=info["columns"], rows=len(frame), sheet=info["sheet"],
             sheets=info["sheets"], roles=roles, split_column=split_key, quality=quality,
             profile=stats, groups=by_group, evaluation=score, metrics=metrics, time=checks,
             leakage_candidates=suspects, warnings=notes, files=[])
    r["markdown"], r["english"] = report(r)
    r["prompt"] = packet(r)
    if out_dir is not None:
        tidy = frame.mask(missing)
        for k, vals in numbers.items():
            if k not in {group, time_col, split_key}:
                tidy[k] = vals
        r["tidy_columns"] = dict(duplicate=_add_column(tidy, "duplicate", duplicate),
                                 source_row=_add_column(tidy, "source_row", frame.index))
        tables["tidy.csv"] = (tidy, ())
        _export(out_dir, tables, r)
    return r
