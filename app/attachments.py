"""Read local problem attachments as *data*. No extraction, formula evaluation or network I/O.

The caller is responsible for selecting local upload paths. Display names are metadata,
never filesystem destinations. Every public result can be serialized with allow_nan=False.
"""
from __future__ import annotations

import csv
import io
import json
import math
import re
import stat
import statistics
import struct
import unicodedata
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time
from itertools import islice
from pathlib import Path, PurePosixPath

from lxml import etree


MiB = 1024 ** 2
MAX_FILES, MAX_FILE_BYTES, MAX_INPUT_BYTES = 24, 32 * MiB, 64 * MiB
MAX_MEMBERS, MAX_EXPANDED_BYTES = 32, 96 * MiB
MAX_ROWS, MAX_COLUMNS, MAX_CELLS = 100_000, 128, 1_000_000
MAX_TABLES, MAX_PAGES, MAX_PASSAGE_CHARS = 32, 80, 72_000
SUPPORTED = frozenset({"csv", "tsv", "xlsx", "txt", "md", "docx", "pdf", "json", "zip"})


@dataclass
class _Budget:
    inputs: int = MAX_INPUT_BYTES
    expanded: int = MAX_EXPANDED_BYTES
    members: int = MAX_MEMBERS
    tables: int = 96
    columns: int = 1536
    cells: int = 2_000_000
    passages: int = 600_000
    keys: int = 200_000


class _Limit(ValueError):
    pass


_SPACE = re.compile(r"\s+")
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff\u202a-\u202e\u2066-\u2069]")
_MISSING = {"", "na", "n/a", "null", "nan", "#n/a", "缺失", "无数据"}
_ID = re.compile(r"(?:^id$|[_.\s-]id$|[_.\s-]code$|^code$|编号|序号|标识|编码|代码|学号|单号|邮编|身份证|^.*ID$)")
_NUMBER = re.compile(r"^[+-]?(?:\d{1,3}(?:,\d{3})+|\d+|\d*\.\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?%?$")
_DATE = re.compile(r"^\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?(?:(?:[T ]\d{1,2}:\d{2}).*)?$")
_CLOCK = re.compile(r"^(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d(?:\.\d+)?)?$")
_EXAMPLE = re.compile(r"样例|示例|例场景|演示|示范|范例|example|sample|demo|template|模板", re.I)
_PROTO = re.compile(r"接口|协议|请求体|返回字段|响应示例|\b(?:HTTP|REST|API|POST|GET)\b", re.I)
_ENDPOINT = re.compile(r"(?<![\w/:.])/[a-zA-Z_][\w./{}-]{0,79}", re.ASCII)
_UNIT = re.compile(
    r"(?:^|[\s_./-])(ms|s|min|h|kg|mg|g|km/h|m/s|km|cm|mm|m|L|ml|°C|℃|°F|"
    r"m²|m³|kWh|kW|MW|Wh|W|V|A|deg|USD|CNY|RMB|%|秒|分钟|小时|米|千米|千克|万元|元)$"
)


def _text(value, limit=1024):
    if value is None:
        return ""
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    s = _SPACE.sub(" ", _CTRL.sub("", str(value))).strip()
    return s if len(s) <= limit else s[:limit - 1] + "…"


def _value(v):
    if isinstance(v, (bool, int)):
        return v if isinstance(v, bool) or abs(v) < 2**53 else str(v)
    if isinstance(v, float):
        return v if math.isfinite(v) else None
    return _text(v, 512) if v is not None else None


def _warn(obj, message):
    if message not in obj["warnings"] and len(obj["warnings"]) < 30:
        obj["warnings"].append(message)


def _profile(name, fmt, kind="document", warning=""):
    return dict(name=name, format=fmt, kind=kind, summary=warning, tables=[], passages=[],
                warnings=[warning] if warning else [], fields=[], endpoints=[], examples=[],
                schema=[], joins=[])


def _number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        n = float(v)
    elif isinstance(v, str) and len(v) < 80 and _NUMBER.fullmatch(v):
        try:
            n = float(v.replace(",", "").rstrip("%"))
        except ValueError:
            return None
    else:
        return None
    return n if math.isfinite(n) else None


def _unit(name):
    u = re.search(r"[（(\[【]([^）)\]】]{1,30})[）)\]】]\s*$", name)
    if u:
        token = u.group(1).strip()
        if re.fullmatch(r"(?i:date|time|name|code|id|optional|optional field)|编号|名称|可选|必填", token):
            return ""
        if re.search(r"[%/°℃²³]|(?:米|克|元|秒|时|天|度|升|吨|辆|人|次|年|分|个|月|日|件|套|只|台|小时|分钟|毫秒|千瓦|千帕|公斤)$", token) or _UNIT.search(token) or re.fullmatch(r"[A-Za-z]{1,6}\d*", token):
            return token
    u = _UNIT.search(name)
    return u.group(1) if u else ("%" if name.endswith("%") else "")


def _date(v, year=False):
    if year and re.fullmatch(r"(?:1[89]|20|21)\d{2}(?:\.0)?", v):
        return v[:4]
    if _CLOCK.fullmatch(v):
        return v
    if _DATE.fullmatch(v):
        v = v.replace("年", "-").replace("月", "-").replace("日", "").replace("/", "-")
        head = re.split("[T ]", v)[0]
        try:
            yyyy, mm, dd = map(int, head.replace(".", "-").split("-"))
            d = date(yyyy, mm, dd).isoformat()
            return d if len(head) == len(v) else datetime.fromisoformat(d + v[len(head):]).isoformat()
        except (ValueError, OverflowError):
            pass
    return None


def _column(name, values):
    strings = [str(v) for v in values if v is not None and str(v).casefold() not in _MISSING]
    counts = Counter(strings)
    n = len(strings)
    c = dict(name=name, type="empty", unit=_unit(name), missing=len(values) - n,
             count=n, unique=len(counts), examples=[_text(v, 128) for v in islice(counts, 3)])
    if not n:
        return c, counts
    is_id = bool(_ID.search(name) or _ID.search(name.lower()))
    if is_id or (n >= 2 and all(re.fullmatch(r"\d+", s) for s in counts)
                 and any(len(s) > 1 and s.startswith("0") for s in counts)):
        c["type"] = "id"
        return c, counts
    year = bool(re.search(r"年(?:度|份)?$|^year$", name, re.I))
    dates = [_date(v, year) for v in counts]
    if all(d is not None for d in dates):
        c.update(type="time", min=min(dates), max=max(dates))
        return c, counts
    numbers = [_number(v) for v in strings]
    valid = [v for v in numbers if v is not None]
    percent = sum(v.endswith("%") for v in strings)
    if valid and len(valid) / n >= .9 and percent in (0, n):
        c.update(type="number", min=min(valid), max=max(valid), numeric_count=len(valid))
        if percent:
            c["unit"] = "%"
        if len(valid) != n:
            c["invalid"] = n - len(valid)
        try:
            med = statistics.median(valid)
            for key, val in (("mean", statistics.fmean(valid)), ("median", med),
                             ("std", statistics.stdev(valid) if len(valid) > 1 else None)):
                if val is not None and math.isfinite(val):
                    c[key] = round(val, 10) if abs(val) >= 1e-8 else val
        except (OverflowError, ValueError, ArithmeticError):
            c["range_warning"] = "数值过大，略去部分统计量。"
    elif len(counts) <= max(12, min(200, n // 3)) and max(map(len, counts)) <= 80:
        c.update(type="category", top=[dict(value=v, count=k) for v, k in counts.most_common(5)])
    else:
        c["type"] = "text"
    return c, counts


def _headers(row):
    names, seen = [], set()
    for idx, value in enumerate(row, 1):
        base = _text(value, 160) or f"列{idx}"
        name, z = base, 1
        while name in seen:
            z += 1
            name = f"{base}_{z}"
        seen.add(name)
        names.append(name)
    return names


def _field(p, field):
    if field and field not in p["fields"] and len(p["fields"]) < 512:
        p["fields"].append(field)


def _keys(name):
    return re.sub(r"[\s_\-.]", "", unicodedata.normalize("NFKC", name).casefold())


def _table(p, budget, name, source, rows, role="data", header=True, *, no_header=False):
    """Profile one table, keeping only bounded samples and candidate key sets."""
    if budget.tables < 1 or budget.columns < 1 or budget.cells < 1 or len(p["tables"]) >= MAX_TABLES:
        _warn(p, "表格、列数或数据格总量已达到上限，后续表未分析。")
        return
    width = min(MAX_COLUMNS, budget.columns)
    records, max_width, cells = [], 0, 0
    truncated = False
    problem = []
    head = None
    for seq, raw in enumerate(rows, 1):
        row = list(islice(raw, width + 1))
        if len(row) > width:
            truncated = True
            row = row[:width]
        if not any(x is not None and (not isinstance(x, str) or x.strip()) for x in row):
            continue
        if head is None:
            if not no_header and header and not all(_number(v) is not None for v in row):
                head = row
                max_width = len(row)
                continue
            head = []
            problem.append("未发现明确表头，使用顺序列名。")
        new_width = max(max_width, len(row))
        next_cells = (len(records) + 1) * new_width
        if len(records) >= MAX_ROWS or next_cells > min(MAX_CELLS, budget.cells):
            truncated = True
            break
        max_width, cells = new_width, next_cells
        if not problem and any(isinstance(v, str) and len(v) > 512 for v in row):
            problem.append("过长单元格仅保留前 512 字符。")
        records.append([_value(v) for v in row])
    if head is None or max_width == 0:
        _warn(p, f"{source} 没有可读取的行。")
        return
    if head and (len(head) < max_width or len({_text(v, 160) for v in head}) != len(head) or any(not _text(v) for v in head)):
        problem.append("空白、重复或缺少的列名已补齐或添加序号。")
    names = _headers(head + [None] * (max_width - len(head)))
    if truncated:
        problem.append("达到行、列或单元格上限，统计只覆盖已读部分。")
    if role == "data" and any(x.casefold() in {"字段", "字段名", "field", "field name", "parameter", "参数"} for x in names) and any(x.casefold() in {"说明", "含义", "取值说明", "类型", "描述", "type", "description"} for x in names):
        role = "reference"
    n_sample = 5 if role == "data" else 24
    table = dict(name=_text(name, 180), source=source, role=role, rows=len(records), columns=[],
                 sample=[{key: row[i] if i < len(row) else None for i, key in enumerate(names)}
                         for row in records[:n_sample]],
                 truncated=truncated, missing=0, warnings=problem)
    budget.tables -= 1
    budget.columns -= max_width
    budget.cells -= cells
    for i, key in enumerate(names):
        c, counts = _column(key, [r[i] if i < len(r) else None for r in records])
        table["columns"].append(c)
        table["missing"] += c["missing"]
        if role == "data" and c["type"] in ("id", "time", "category", "text") and counts:
            if len(counts) <= min(budget.keys, 25000) and max(map(len, counts)) <= 96:
                # Discard these private indexes once cross-file overlap has been checked.
                table.setdefault("_index", {})[key] = set(counts)
                budget.keys -= len(counts)
        if c.get("invalid"):
            problem.append(f"{key} 有 {c['invalid']} 个非数值项未参与统计。")
    if role == "reference":
        normalized = {key.casefold(): i for i, key in enumerate(names)}
        def lookup(row, *aliases):
            for label in aliases:
                j = normalized.get(label)
                if j is not None and j < len(row):
                    return _text(row[j], 512)
            return ""
        for n, r in enumerate(records[:256], 2):
            key = lookup(r, "字段", "字段名", "field", "field name", "parameter", "参数", "参数名")
            if not key:
                continue
            _field(p, key)
            if len(p["schema"]) < 512:
                p["schema"].append(dict(name=key, type=lookup(r, "类型", "type"),
                    required=lookup(r, "必填", "required"), description=lookup(r, "含义", "说明", "取值说明", "描述", "description"),
                    source=f"{source} 行{n}", table=table["name"]))
    for msg in problem[:4]:
        _warn(p, f"{source}　{msg}")
    p["tables"].append(table)
    return table


def _decode(data):
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16"), "UTF-16"
    if b"\x00" in data[:4096]:
        raise _Limit("内容疑似二进制，请改用 UTF-8 文本。")
    try:
        return data.decode("utf-8-sig"), "UTF-8"
    except UnicodeDecodeError:
        return data.decode("gb18030"), "GB18030"


def _csv(p, b, text):
    fmt = p["format"]
    sep = "\t" if fmt == "tsv" else ","
    if fmt == "csv":
        try:
            sep = csv.Sniffer().sniff(text[:8192], delimiters=",;\t|").delimiter
        except csv.Error:
            pass
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=sep)
    role = "example" if _EXAMPLE.search(PurePosixPath(p["name"]).stem) else "data"
    _table(p, b, PurePosixPath(p["name"]).stem, "文本表", reader, role)


def _flat(obj, prefix="", depth=0):
    out = {}
    if isinstance(obj, dict) and depth < 6:
        for k, v in islice(obj.items(), MAX_COLUMNS + 1):
            key = _text(k, 160)
            path = f"{prefix}.{key}" if prefix else key
            if isinstance(v, dict):
                out.update(_flat(v, path, depth + 1))
            elif isinstance(v, list):
                out[path] = _text(json.dumps(v[:5], ensure_ascii=False), 240)
            else:
                out[path] = v
            if len(out) > MAX_COLUMNS:
                break
    return out


def _json_example(p, value, text, source):
    keys = list(_flat(value)) if isinstance(value, dict) else []
    if isinstance(value, list):
        keys = list(dict.fromkeys(k for item in value[:4] for k in _flat(item)))
    for key in keys:
        _field(p, key)
    if len(p["examples"]) < 36:
        p["examples"].append(dict(source=source, text=_text(text, 1700), fields=keys[:MAX_COLUMNS]))


def _json_rows(p, b, rows, name, example):
    if not rows:
        return
    role = "example" if example or _EXAMPLE.search(name) else "data"
    if all(isinstance(r, dict) for r in rows):
        columns = {}
        for obj in rows[:MAX_ROWS]:
            columns.update(dict.fromkeys(_flat(obj)))
            if len(columns) > MAX_COLUMNS:
                break
        keys = list(columns)
        def records():
            yield keys
            for obj in rows:
                row = _flat(obj)
                yield (row.get(k) for k in keys)
        _table(p, b, name, name, records(), role)
    elif all(isinstance(r, list) for r in rows):
        _table(p, b, name, name, iter(rows), role)
    elif all(not isinstance(r, (list, dict)) for r in rows):
        _table(p, b, name, name, ([v] for v in rows), role, no_header=True)
    else:
        _warn(p, f"{name} 的元素结构不同，未合并成观测表。")


def _json(p, b, text):
    if len(text) > 8 * MiB:
        raise _Limit("JSON 超过 8 百万字符，请分表后上传。")
    obj = json.loads(text)
    is_example = bool(_EXAMPLE.search(PurePosixPath(p["name"]).stem))
    if isinstance(obj, list):
        _json_rows(p, b, obj, "$", is_example)
    elif isinstance(obj, dict):
        arrays = [(k, v) for k, v in obj.items() if isinstance(v, list)]
        # A column-oriented object is distinct from a list of nested record sets.
        if len(arrays) == len(obj) and len(arrays) >= 2 and len({len(v) for _, v in arrays}) == 1 and all(not isinstance(r, (list, dict)) for _, a in arrays for r in a):
            def records():
                yield [k for k, _ in arrays[:MAX_COLUMNS + 1]]
                yield from zip(*(v for _, v in arrays[:MAX_COLUMNS + 1]))
            _table(p, b, "$", "$", records(), "example" if is_example else "data")
        else:
            for k, arr in arrays[:MAX_TABLES]:
                if arr and isinstance(arr[0], (dict, list)):
                    _json_rows(p, b, arr, "$." + _text(k, 120), is_example)
    if not p["tables"] or is_example:
        _json_example(p, obj, text, "JSON $")
        _passage(p, b, "JSON $", text, detect=False)
        p["kind"] = "example"
        _warn(p, "对象或示例只作字段与格式参考，不视为多行实测记录。")


def _passage(p, b, source, raw, detect=True):
    if not raw or not raw.strip():
        return
    left = min(b.passages, MAX_PASSAGE_CHARS - p.get("_chars", 0))
    if left < 40 or len(p["passages"]) >= 1200:
        _warn(p, "原文摘录达到上限，后续段落未全部展示。")
        return
    value = _text(raw, min(left, 3000))
    if value.endswith("…"):
        _warn(p, "过长的单段正文已截短，完整内容请查原附件。")
    p["passages"].append(f"[{source}] {value}")
    p["_chars"] = p.get("_chars", 0) + len(value)
    b.passages -= len(value)
    if _PROTO.search(value):
        p["_protocol"] = True
    if p.get("_protocol") or re.search(r"指令|响应|调用", value):
        for route in _ENDPOINT.findall(value):
            route = route.rstrip(".")
            if route not in p["endpoints"] and len(p["endpoints"]) < 80:
                p["endpoints"].append(route)
    if detect and raw.lstrip().startswith(("{", "[")) and len(raw) <= 16000:
        try:
            obj = json.loads(raw)
            if isinstance(obj, (dict, list)):
                _json_example(p, obj, raw, source)
        except (ValueError, RecursionError):
            pass


def _text_doc(p, b, text):
    # Keep source line numbers and extract pipe tables without treating code as measurements.
    lines = list(islice(io.StringIO(text), 5001))
    if len(lines) > 5000:
        _warn(p, "正文仅读取前 5000 行。")
    i = 0
    while i < min(len(lines), 5000):
        line = lines[i].strip()
        if "|" in line and i + 1 < len(lines) and re.fullmatch(r"[\s|:-]+", lines[i + 1]) and "---" in lines[i + 1]:
            last = i + 2
            while last < len(lines) and "|" in lines[last] and lines[last].strip():
                last += 1
            selected = [line] + lines[i + 2:last]
            rows = ([cell.strip() for cell in row.strip().strip("|").split("|")] for row in selected)
            _table(p, b, f"表{len(p['tables']) + 1}", f"行{i+1}–{last}", rows,
                   "example" if i and _EXAMPLE.search(lines[i-1]) else "reference")
        if line.startswith(("{", "[")):
            # Decode just the candidate block, never execute snippets or follow URLs.
            buf = "".join(lines[i:i + 80])[:16000].lstrip()
            try:
                obj, end = json.JSONDecoder().raw_decode(buf)
                if isinstance(obj, (list, dict)):
                    block = buf[:end]
                    n = block.count("\n") + 1
                    src = f"行{i+1}" if n == 1 else f"行{i+1}–{i+n}"
                    _json_example(p, obj, block, src)
                    _passage(p, b, src, block, detect=False)
                    i += n
                    continue
            except (ValueError, RecursionError):
                pass
        _passage(p, b, f"行{i+1}", line)
        i += 1


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"


def _word_text(el):
    """Preserve inline Office Math, including fractions and degree superscripts."""
    tag = el.tag
    if tag in (_W + "t", _M + "t"):
        return el.text or ""
    if tag in (_W + "br", _W + "cr", _W + "tab"):
        return " "
    if tag in (_W + "del", _W + "instrText", _W + "pPr", _W + "rPr", _W + "tcPr"):
        return ""
    if tag == _M + "f":
        num, den = el.find(_M + "num"), el.find(_M + "den")
        if num is not None and den is not None:
            return f"({_word_text(num)}) / ({_word_text(den)})"
    if tag in (_M + "sSup", _M + "sSub", _M + "sSubSup"):
        items = {_tag: _word_text(obj) for _tag in ("e", "sup", "sub")
                 if (obj := el.find(_M + _tag)) is not None}
        base = items.get("e", "")
        if "sub" in items:
            base += "_(" + items["sub"] + ")"
        if "sup" in items:
            base += "°" if items["sup"] in ("∘", "°") else "^(" + items["sup"] + ")"
        return base
    if tag == _M + "rad":
        return "√(" + "".join(_word_text(c) for c in el if c.tag == _M + "e") + ")"
    return "".join(_word_text(child) for child in el)


def _word_rows(tbl):
    for tr in tbl.iterchildren(_W + "tr"):
        row = []
        for cell in tr.iterchildren(_W + "tc"):
            parts = [_word_text(par) for par in cell.iterchildren(_W + "p")]
            row.append(_text(" ".join(parts)))
            span = cell.find(f"{_W}tcPr/{_W}gridSpan")
            if span is not None:
                n = int(span.get(_W + "val", "1"))
                row.extend([""] * min(MAX_COLUMNS, max(0, n - 1)))
            if len(row) > MAX_COLUMNS:
                break
        yield row


def _docx(p, b, z):
    info = z.getinfo("word/document.xml")
    if info.file_size > 20 * MiB:
        raise _Limit("Word 正文 XML 过大，请拆分文档。")
    xml = z.read(info)
    parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False, huge_tree=False)
    root = etree.fromstring(xml, parser)
    if root.getroottree().docinfo.doctype:
        raise _Limit("Word 文件包含不支持的实体声明。")
    body = root.find(_W + "body")
    if body is None:
        raise _Limit("找不到 Word 正文。")
    count = tcount = 0
    previous, section, endpoint = "", "", ""
    for el in body:
        if el.tag == _W + "p":
            count += 1
            val = _word_text(el).strip()
            if not val:
                continue
            if re.match(r"^(?:\d+\.)+\s*[^0-9]|^表\s*\d+", val) or len(val) < 60 and _EXAMPLE.search(val):
                section = val[:120]
            route = re.search(r"\b(?:POST|GET|PUT|DELETE|PATCH)\s+(/[A-Za-z0-9_./-]+)", val)
            if route:
                endpoint = route[1]
            _passage(p, b, f"段{count}", val)
            previous = _text(val, 120)
        elif el.tag == _W + "tbl":
            tcount += 1
            src = f"表{tcount}"
            context = section if section and section != previous else ""
            label = " ".join(x for x in (endpoint if endpoint and endpoint not in context else "", context, previous) if x)
            role = "example" if _EXAMPLE.search(label) else "reference"
            if role == "example":
                label = section or previous
            rows = _word_rows(el)
            def evidence():
                for i, r in enumerate(rows, 1):
                    _passage(p, b, f"{src} 行{i}", " | ".join(r), detect=False)
                    yield r
            _table(p, b, f"{src} {label}".strip(), src, evidence(), role)
    if root.find(f".//{_W}drawing") is not None:
        _warn(p, "Word 内嵌插图未做文字识别。")


def _xlsx(p, b, stream):
    from openpyxl import load_workbook
    wb = load_workbook(stream, read_only=True, data_only=False, keep_links=False)
    try:
        for index, ws in enumerate(wb.worksheets):
            if index >= MAX_TABLES or b.tables <= 0 or b.cells <= 0:
                _warn(p, "工作表数量或数据量达到上限，未读取后续工作表。")
                break
            if ws.sheet_state != "visible":
                _warn(p, f"工作表 {ws.title} 在原文件中隐藏。")
            if hasattr(ws, "reset_dimensions"):
                ws.reset_dimensions()
            formulas = 0
            def rows():
                nonlocal formulas
                for line, record in enumerate(ws.iter_rows(max_col=MAX_COLUMNS + 1), 1):
                    if line > MAX_ROWS + 1:
                        _warn(p, f"工作表 {ws.title} 仅读取前 {MAX_ROWS + 1} 个物理行。")
                        break
                    row = []
                    for cell in record:
                        if cell.data_type == "f":
                            formulas += 1
                            row.append(None)
                        else:
                            row.append(cell.value)
                    while row and row[-1] is None:
                        row.pop()
                    if row:
                        yield row
            task = _table(p, b, ws.title, "工作表 " + ws.title, rows(),
                          "example" if _EXAMPLE.search(ws.title) else "data")
            if formulas:
                msg = f"工作表 {ws.title} 有 {formulas} 个公式单元格，未执行或计入数值统计。"
                _warn(p, msg)
                if task:
                    _warn(task, msg)
    finally:
        wb.close()


def _pdf(p, b, data):
    import pymupdf
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        if doc.needs_pass:
            raise _Limit("PDF 有密码保护，未读取。")
        if len(doc) > MAX_PAGES:
            _warn(p, f"PDF 仅读取前 {MAX_PAGES} 页。")
        blanks = 0
        for i in range(min(len(doc), MAX_PAGES)):
            page = doc[i]
            text = page.get_text("text", sort=True)
            if not text.strip():
                blanks += 1
                continue
            for n, line in enumerate(text.splitlines()[:2000], 1):
                _passage(p, b, f"第{i+1}页 行{n}", line)
            if p.get("_chars", 0) >= MAX_PASSAGE_CHARS - 40:
                _warn(p, "PDF 摘录已经达到上限。")
                break
        if blanks:
            _warn(p, f"{blanks} 页没有可读取文字，扫描图像需另做 OCR。")
        _warn(p, "PDF 按页提取文本，复杂表格、公式和多栏顺序请对照原件。")


def _zip(data):
    # Bound the central directory *before* ZipFile allocates one ZipInfo per entry.
    pos = data.rfind(b"PK\x05\x06", max(0, len(data) - 65557))
    if pos < 0 or len(data) - pos < 22:
        raise _Limit("压缩包或 Office 文件不完整。")
    disk, directory, entries, total, size, offset = struct.unpack_from("<4H2I", data, pos+4)
    if disk or directory or entries != total or total > 2048 or size > 2 * MiB or offset + size > pos:
        raise _Limit("压缩目录过大、跨卷或使用了不支持的 ZIP64 格式。")
    return zipfile.ZipFile(io.BytesIO(data))


def _safe_member(info):
    name = info.filename.replace("\\", "/")
    mode = (info.external_attr >> 16) & 0xffff
    if info.flag_bits & 1 or info.compress_type not in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED):
        return False
    if info.orig_filename != info.filename or stat.S_ISLNK(mode) or stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR):
        return False
    if not name or name.startswith("/") or ":" in name or ".." in name.split("/") or _CTRL.search(name):
        return False
    return len(name) <= 320 and info.file_size <= MAX_EXPANDED_BYTES and info.file_size <= max(512 * 1024, 300 * info.compress_size)


def _office(p, b, data):
    with _zip(data) as z:
        infos = z.infolist()
        if not all(_safe_member(info) for info in infos):
            raise _Limit("Office 包含不安全路径、加密内容或异常压缩比例。")
        if len({i.filename for i in infos}) != len(infos):
            raise _Limit("Office 内部文件名冲突。")
        total = sum(i.file_size for i in infos)
        if total > b.expanded:
            raise _Limit("Office 解压总量超出批次上限。")
        b.expanded -= total
        if any(i.filename.lower().endswith("vbaproject.bin") for i in infos):
            _warn(p, "忽略内嵌宏，仅提取文档数据。")
        if p["format"] == "docx":
            _docx(p, b, z)
            return
        for info in infos:
            if not info.filename.lower().endswith((".rels", ".xml")):
                continue
            with z.open(info) as stream:
                prefix = b""
                while block := stream.read(65536):
                    raw = prefix + block.replace(b"\x00", b"")
                    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
                        raise _Limit("电子表格包含不支持的实体声明。")
                    prefix = raw[-10:]
    _xlsx(p, b, io.BytesIO(data))


def _archive(p, b, data):
    profiles, seen = [], set()
    with _zip(data) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            if b.members == 0:
                _warn(p, f"整批压缩包最多读取 {MAX_MEMBERS} 个成员。")
                break
            if not _safe_member(info):
                _warn(p, "已跳过不安全路径、链接、加密文件或异常压缩比例的成员。")
                continue
            name = info.filename.replace("\\", "/")
            if not (info.flag_bits & 0x800) and not name.isascii():
                try:
                    name = name.encode("cp437").decode("gb18030")
                except UnicodeError:
                    pass
            fmt = PurePosixPath(name).suffix[1:].lower()
            if name.startswith("__MACOSX/") or PurePosixPath(name).name.startswith(("~$", "._")):
                continue
            if fmt not in SUPPORTED or fmt == "zip":
                _warn(p, "跳过嵌套 ZIP 或不支持的文件类型，仅处理数据文件和文档。")
                continue
            if name.casefold() in seen:
                _warn(p, "压缩包内存在重名文件，只读取首次出现的成员。")
                continue
            seen.add(name.casefold())
            if info.file_size > min(MAX_FILE_BYTES, b.expanded):
                _warn(p, f"{_text(name, 100)} 超出单文件或批次解压限制。")
                continue
            b.expanded -= info.file_size
            b.members -= 1
            child = f"{p['name']}/{_text(name, 280)}"
            try:
                content = z.read(info)
            except (OSError, ValueError, RuntimeError, zipfile.BadZipFile):
                profiles.append(_profile(child, fmt, "error", "压缩成员损坏或无法读取。"))
                continue
            profiles.extend(_inspect(child, fmt, b, content))
    if not profiles:
        _warn(p, "压缩包中没有可读的支持文件。")
    if p["warnings"]:
        p.update(kind="archive", summary=f"压缩包中读取 {len(profiles)} 个附件，部分内容已跳过。")
        profiles.append(p)
    return profiles


def _summary(p):
    p.pop("_chars", None)
    protocol = p.pop("_protocol", False)
    actual = [t for t in p["tables"] if t["role"] == "data"]
    examples = sum(t["role"] == "example" for t in p["tables"])
    if actual:
        p["kind"] = "data"
        text = []
        for t in actual[:3]:
            fields = "、".join(c["name"] for c in t["columns"][:6])
            prefix = "已读" if t["truncated"] else ""
            text.append(f"{t['name']} {prefix}{t['rows']} 行 × {len(t['columns'])} 列，缺失 {t['missing']} 格。字段含 {fields}")
        p["summary"] = "。".join(text) + "。"
    else:
        if protocol and (p["endpoints"] or p["schema"]):
            p["kind"] = "protocol"
        elif examples and examples == len(p["tables"]):
            p["kind"] = "example"
        title = _text(p["passages"][0].split("] ", 1)[-1], 65) if p["passages"] else ""
        details = [title] if title else []
        if p["tables"]:
            details.append(f"{len(p['tables'])} 张表，其中 {examples} 张为示例")
        if p["endpoints"]:
            details.append("接口 " + "、".join(p["endpoints"][:8]))
        if p["fields"]:
            details.append(f"{len(p['fields'])} 个字段，如 " + "、".join(p["fields"][:7]))
        if p["examples"]:
            details.append(f"{len(p['examples'])} 个 JSON 示例")
        if p["kind"] in ("protocol", "example"):
            details.append("规则或样例不计入实验数据")
        if not details:
            _warn(p, "附件为空或未读出可用内容。")
        p["summary"] = "。".join(details) + "。" if details else p["warnings"][0]
    return p


def _inspect(name, fmt, b, data):
    p = _profile(name, fmt)
    try:
        if fmt == "zip":
            return _archive(p, b, data)
        if fmt in {"xlsx", "docx"}:
            _office(p, b, data)
        elif fmt == "pdf":
            _pdf(p, b, data)
        else:
            text, p["encoding"] = _decode(data)
            if fmt in {"csv", "tsv"}:
                _csv(p, b, text)
            elif fmt == "json":
                _json(p, b, text)
            else:
                _text_doc(p, b, text)
        return [_summary(p)]
    except _Limit as e:
        return [_profile(name, fmt, "error", str(e))]
    except Exception as e:
        # A malformed attachment must not abort the other independent files.
        if isinstance(e, UnicodeError):
            reason = "无法识别文本编码，请使用 UTF-8、UTF-16 或 GB18030。"
        elif isinstance(e, json.JSONDecodeError):
            reason = f"JSON 格式有误，请检查第 {e.lineno} 行第 {e.colno} 列。"
        else:
            reason = f"无法读取，文件可能损坏、受保护或与扩展名不符（{type(e).__name__}）。"
        return [_profile(name, fmt, "error", reason)]


def _joins(profiles):
    seen = defaultdict(list)
    for p in profiles:
        for t in p["tables"]:
            indices = t.pop("_index", {})
            for c in t["columns"]:
                key = c["name"]
                if key not in indices or c["unit"]:
                    continue
                values = indices[key]
                norm = _keys(key)
                if not norm or re.fullmatch(r"列\d+|序号|index", norm):
                    continue
                for op, ot, oc, other in seen[norm][:16]:
                    if ot is t or len(p["joins"]) >= 12 or len(op["joins"]) >= 12:
                        continue
                    one, other_one = c["unique"] == c["count"], oc["unique"] == oc["count"]
                    if not one and not other_one and c["type"] not in {"time", "id"}:
                        continue
                    overlap = len(values & other)
                    if not overlap:
                        continue
                    direction = ("一" if one else "多", "一" if other_one else "多")
                    note = ("两边都有重复值，直接联结会放大行数，先核对组合键或聚合。"
                            if not one and not other_one else "按已读非空值推测，合并前请核对字段含义、缺失与时间粒度。")
                    for a, x, i, d, y, j, relation in (
                        (p, t, c, op, ot, oc, direction), (op, ot, oc, p, t, c, direction[::-1])):
                        a["joins"].append(dict(table=x["name"], column=i["name"], other_file=d["name"],
                            other_table=y["name"], other_column=j["name"], overlap=overlap,
                            relation="对".join(relation), note=note))
                seen[norm].append((p, t, c, values))


def inspect_attachments(files):
    """Return local, JSON-safe evidence profiles for (display name, Path) pairs.

    ZIP contents are flattened into package/member profiles. Any skipped or
    unreadable attachment is represented by a warning, never sent elsewhere.
    """
    b = _Budget()
    profiles = []
    for i, (display, path) in enumerate(files):
        if i >= MAX_FILES:
            profiles.append(_profile("其他附件", "", "error", f"一次最多读取 {MAX_FILES} 个附件。"))
            break
        name = _text(PurePosixPath(str(display).replace("\\", "/")).name, 220) or f"附件{i + 1}"
        fmt = PurePosixPath(name).suffix[1:].lower()
        if fmt not in SUPPORTED:
            profiles.append(_profile(name, fmt, "unsupported", "不支持该格式，未打开文件。"))
            continue
        try:
            if str(path).startswith(("\\\\", "//")) or "://" in str(path):
                raise _Limit("仅读取本机常规文件。")
            src = Path(path)
            info = src.lstat()
            if not stat.S_ISREG(info.st_mode) or src.is_symlink():
                raise _Limit("仅读取本机常规文件。")
            cap = min(MAX_FILE_BYTES, b.inputs)
            if info.st_size > cap:
                raise _Limit("超过单文件 32 MiB 或附件合计 64 MiB 的上限。")
            with src.open("rb") as f:
                data = f.read(cap + 1)
            if len(data) > cap:
                raise _Limit("附件超过容量限制。")
            b.inputs -= len(data)
            profiles.extend(_inspect(name, fmt, b, data))
        except (OSError, ValueError, TypeError) as e:
            profiles.append(_profile(name, fmt, "error", str(e) if isinstance(e, _Limit) else "无法打开本机附件。"))
    _joins(profiles)
    return profiles
