"""Read one flat table, keeping source row numbers. Never run formulas or open external links."""
from __future__ import annotations

import csv
import datetime as dt
import io
import hashlib
import re
import zipfile
from pathlib import Path
from xml.etree.ElementTree import ParseError

import pandas as pd

MAX_ROWS = 250_000
MAX_COLS = 1000
MAX_CELLS = 3_000_000
NA_TOKENS = {"", "na", "n/a", "nan", "none", "null", "#n/a", "#div/0!", "#value!", "#ref!",
             "#null!", "#name?", "#num!", "缺失", "无数据", "—", "--"}


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, (dt.date,dt.time)):
        return value.isoformat()
    return str(value).strip()


def _excel(data, sheet, info, notes):
    import openpyxl
    from openpyxl.utils.exceptions import InvalidFileException
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > 320 * 1024**2:
                raise ValueError("XLSX 解压后过大。请单独导出所需工作表。")
        book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True, keep_links=False)
    except (KeyError, zipfile.BadZipFile, InvalidFileException, ParseError, OSError, TypeError) as exc:
        raise ValueError("无法读取工作簿，请使用未加密、有效的 .xlsx 文件。") from exc
    try:
        sheets = [w.title for w in book.worksheets]
        if not sheets:
            raise ValueError("工作簿没有工作表。")
        chosen = sheet or next((w.title for w in book.worksheets if w.sheet_state == "visible"), sheets[0])
        if chosen not in sheets:
            raise ValueError("没有该工作表。可选 " + "、".join(sheets))
        ws = book[chosen]
        if (ws.max_row or 1) * (ws.max_column or 1) > MAX_CELLS:
            raise ValueError("工作表显示区域超过 300 万格，请先移除多余空白格式或另存筛选结果。")
        info.update(sheets=sheets, sheet=chosen, encoding="XLSX", delimiter=None)
        notes.append("XLSX 只读当前工作表的已存值，不运行公式。公式缓存可能为空或过期，请在电子表格软件中核对。")
        for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
            yield i, [_cell(x) for x in row]
    finally:
        book.close()


def _flat(data, ext, info):
    if data.startswith((b"\xff\xfe",b"\xfe\xff")):
        encoding = "utf-16"
    else:
        try:
            data.decode("utf-8-sig")
            encoding = "utf-8-sig" if data.startswith(b"\xef\xbb\xbf") else "utf-8"
        except UnicodeError:
            encoding = "gb18030"
    try:
        text = data.decode(encoding)
    except UnicodeDecodeError as e:
        raise ValueError("无法识别编码，请将表格另存为 UTF-8 CSV。") from e
    if "\x00" in text:
        raise ValueError("输入含二进制字符，请检查文件类型。")
    delim = "\t" if ext == ".tsv" else ","
    if ext == ".csv":
        try:
            delim = csv.Sniffer().sniff(text[:8192], delimiters=",;\t").delimiter
        except csv.Error:
            first = next((line for line in text.splitlines() if line.strip()), "")
            if first.count("\t") > first.count(","):
                delim = "\t"
            elif first.count(";") > first.count(","):
                delim = ";"
    info.update(encoding=encoding, delimiter=delim, sheet="", sheets=[])
    try:
        reader = csv.reader(io.StringIO(text,newline=""), delimiter=delim, strict=True)
        last = 0
        for row in reader:
            yield last + 1, [_cell(x) for x in row]
            last = reader.line_num
    except csv.Error as err:
        raise ValueError(f"文件第 {reader.line_num} 行附近引号或分隔符不规范。") from err


def _unique_names(cells, notes):
    seen, names = set(), []
    for pos, label in enumerate(cells, start=1):
        label = re.sub(r"[\x00-\x1f]+", " ", label).strip()
        if len(label) > 180:
            raise ValueError("表头字段超过 180 字，请检查标题行。")
        base = label or f"column_{pos}"
        candidate = base
        k = 2
        while candidate in seen:
            candidate = f"{base}__{k}"
            k += 1
        seen.add(candidate)
        if candidate != label:
            notes.append(f"第 {pos} 列为空白或重名表头，分析中使用 {candidate}。")
        names.append(candidate)
    return names


def _header_index(rows):
    # A title or notes can precede the header. Do not skip real data rows to maximize text matches.
    counts = [sum(bool(x) for x in row) for _, row in rows[:24]]
    if len(counts) < 2 or counts[0] >= 2:
        return 0
    for i, size in enumerate(counts[1:], 1):
        if size >= 2 and sum(bool(x) and not _is_float(x) for x in rows[i][1]) >= 2:
            return i
    return 0


def _is_float(x):
    try:
        float(x)
        return True
    except ValueError:
        return False


def load(path, sheet=""):
    path = Path(path)
    ext = path.suffix.lower()
    if not path.is_file() or ext not in (".csv", ".tsv", ".xlsx"):
        raise ValueError("请提供 .csv、.tsv 或 .xlsx 文件。")
    if ext != ".xlsx" and sheet:
        raise ValueError("只有 XLSX 可以设置工作表名称。")
    if path.stat().st_size > 50 * 1024**2:
        raise ValueError("输入超过 50 MiB，请裁剪到所需的数据区域。")
    data = path.read_bytes()
    notes = []
    info = dict(file=path.name, sha256=hashlib.sha256(data).hexdigest(), blank_rows=0)
    lines = _excel(data, sheet, info, notes) if ext == ".xlsx" else _flat(data, ext, info)
    rows, size = [], 0
    try:
        for line, row in lines:
            if not any(row):
                info["blank_rows"] += 1
                continue
            size += len(row)
            if len(row) > MAX_COLS or len(rows) > MAX_ROWS + 24 or size > MAX_CELLS:
                raise ValueError("请控制在 25 万行、1,000 列和 300 万格以内。")
            rows.append((line,row))
    finally:
        lines.close()
    if len(rows) < 2:
        raise ValueError("没有表头和可分析的数据行。")
    start = _header_index(rows)
    if start:
        notes.append(f"按内容识别第 {rows[start][0]} 行为表头。请确认前置说明及计量单位。")
    header_row, values = rows[start]
    tail = rows[start+1:]
    if not tail or len(tail)>MAX_ROWS:
        raise ValueError("表头后没有数据或超过 25 万条记录。")
    if ext != ".xlsx":
        bad = next((i for i,r in tail if len(r)!=len(values)),None)
        if bad:
            raise ValueError(f"第 {bad} 行的列数与第 {header_row} 行表头不符，未静默丢弃。")
    size = max(len(values), max(len(r) for _,r in tail))
    labels = _unique_names(values + [""]*(size-len(values)), notes)
    if len(tail)*len(labels)>MAX_CELLS:
        raise ValueError("数据区域超过 300 万格，请拆分。")
    frame = pd.DataFrame.from_records(
        [r+[""]*(size-len(r)) for _,r in tail], columns=labels, index=[i for i,r in tail])
    info.update(header_row=header_row, rows=len(frame), columns=labels)
    if info["blank_rows"]:
        notes.append(f"已跳过 {info['blank_rows']} 个全空行。来源行号保留输入文件中的位置。")
    return frame, info, notes


def inspect_table(path,sheet=""):
    _, info, notes = load(path,sheet)
    return {**info,"warnings":notes}
