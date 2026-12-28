"""本地算法选择和运行。JSON 配置只能引用 CSV 数据，不能包含可执行代码。"""
from __future__ import annotations

import argparse
import csv
import hashlib
import inspect
import json
import math
from pathlib import Path
import sys
from importlib.metadata import version

from . import BASE, catalog, example, model_function, run


def _digest(payload):
    return hashlib.sha256(payload).hexdigest()


def csv_reference(spec, parent):
    """从参数文件所在目录读取 CSV。column 产生一维数组，columns 始终产生二维数组。"""
    unexpected = set(spec) - {"$csv", "column", "columns", "where", "start", "stop", "text"}
    if unexpected or ("column" in spec) == ("columns" in spec):
        raise ValueError("CSV 引用需提供 column 或 columns 之一。未知字段 " + str(sorted(unexpected)))
    source = parent / spec["$csv"]
    if source.suffix.lower() != ".csv" or str(source).startswith(("\\\\", "//")):
        raise ValueError("只接受本机磁盘上的 .csv 文件。")
    single = "column" in spec
    names = [spec["column"]] if single else spec["columns"]
    where = spec.get("where", {})
    if not isinstance(names, list) or not names or not all(isinstance(name, str) for name in names):
        raise ValueError("column 需为列名，columns 需为列名数组。")
    if not isinstance(where, dict) or not isinstance(spec.get("text", False), bool):
        raise ValueError("where 需为字段与筛选值的映射，text 应为布尔值。")
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        headers = rows.fieldnames or []
        if not headers or len(set(headers)) != len(headers):
            raise ValueError(f"{source.name} 缺少表头或表头重名。")
        missing = set(names + list(where)) - set(headers)
        if missing:
            raise ValueError(f"{source.name} 缺少列 {sorted(missing)}。")
        output = []
        for lineno, row in enumerate(rows, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{source.name} 第 {lineno} 行列数与表头不符。")
            if any(row[key] != str(value) for key, value in where.items()):
                continue
            values = [row[name] for name in names]
            if not spec.get("text", False):
                try:
                    numbers = [float(value) for value in values]
                    if not all(map(math.isfinite, numbers)):
                        raise ValueError
                    values = [int(v) if v.is_integer() else v for v in numbers]
                except ValueError as exc:
                    raise ValueError(f"{source.name} 第 {lineno} 行的字段 {names} 有缺失或非有限数值。") from exc
            output.append(values[0] if single else values)
    return output[spec.get("start"):spec.get("stop")]


def parameters(source):
    source = Path(source).resolve()
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("配置文件顶层需为参数对象。")
    return {k: csv_reference(v, source.parent) if isinstance(v, dict) and "$csv" in v else v
            for k, v in data.items()}


def payload(method_id, source=None):
    params = parameters(source) if source is not None else example(method_id)
    bound = inspect.signature(model_function(method_id)).bind(**params)
    bound.apply_defaults()
    serialized = json.dumps(bound.arguments, ensure_ascii=False, sort_keys=True,
                            separators=(",", ":"), allow_nan=False).encode()
    card = catalog()[method_id]
    result = run(method_id, params)
    return {"method": method_id, "title": card["title"],
            "input": Path(source).name if source is not None else "synthetic_teaching_example",
            "parameters_sha256": _digest(serialized),
            "versions": {name: version(name) for name in
                         ["numpy", "scipy", "networkx", "statsmodels", "scikit-learn"]},
            "seed": bound.arguments.get("seed"), "result": result,
            "review": {"baseline": card["baseline"], "validation": card["validation"],
                       "sensitivity": card["sensitivity"], "pitfalls": card["pitfalls"]}}


def main(argv=None):
    extended = {row["id"]:row for row in json.loads((BASE/"extended.json").read_text("utf8"))}
    all_cards = {**catalog(), **extended}
    parser = argparse.ArgumentParser(description="本地选模工具。无需联网，省略 --input 时仅运行合成教学样例。")
    parser.add_argument("method", nargs="?", choices=sorted(all_cards), metavar="METHOD",
                        help="方法 ID，如 ode、lp、time_series")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--list", action="store_true", help="列出方法 ID、题型和名称")
    actions.add_argument("--find", help="在核心和扩展卡中搜索方法名、标签、关键词、场景或原理")
    actions.add_argument("--example", action="store_true", help="导出可直接修改的合成输入 JSON")
    actions.add_argument("--describe", action="store_true", help="查看算法卡、函数签名及特定模板说明")
    actions.add_argument("--input", type=Path, help="运行自定义 JSON 参数文件，可引用本机 CSV")
    parser.add_argument("--output", "-o", type=Path, help="保存输出为 UTF-8 文本或 JSON，默认打印到终端")
    parser.add_argument("--force", action="store_true", help="允许替换已存在的结果文件")
    args = parser.parse_args(argv)
    if args.method is None and (args.example or args.describe or args.input):
        parser.error("请提供方法 ID。")
    if (args.list or args.find is not None) and args.method:
        parser.error("--list、--find 不接受单独的方法 ID。")
    try:
        if not args.method:
            query = (args.find or "").strip().casefold()
            rows = []
            for c in all_cards.values():
                search = " ".join([c["id"], c["title"], c["plain"], c["example"], c["principle"],
                                   *c["tags"], *c["keywords"]]).casefold()
                if query in search:
                    mode = "可运行" if c["template"] else "扩展讲解"
                    rows.append(f"{c['id']:<25} {''.join(c['types']):6}  [{mode}]  {c['title']}")
            content = "\n".join(rows) or "未找到匹配方法。请缩短关键词或试用中英文名称。"
        elif args.method in extended:
            data = extended[args.method]
            if args.input or args.example:
                hint = f"可对照 {data['parent']} 的可运行示例。" if data["parent"] else ""
                raise ValueError("扩展卡只提供讲解，请用 --describe。"+hint)
            content = json.dumps(data, indent=2, ensure_ascii=False)
        else:
            if args.example:
                data = example(args.method)
            elif args.describe:
                fn = model_function(args.method)
                data = {**catalog()[args.method], "signature": str(inspect.signature(fn)),
                        "implementation": fn.__doc__}
            else:
                data = payload(args.method, args.input)
            content = json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False)
        if args.output:
            if args.input and args.output.resolve() == args.input.resolve():
                raise ValueError("输入与输出不能是同一文件。")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("w" if args.force else "x", encoding="utf-8") as f:
                f.write(content+"\n")
        else:
            if hasattr(sys.stdout, "reconfigure") and not sys.stdout.isatty():
                sys.stdout.reconfigure(encoding="utf-8")
            print(content)
    except FileExistsError:
        print("结果已存在，请换名，或确认后加 --force。", file=sys.stderr)
        return 2
    except (ValueError, KeyError, TypeError, OSError, ArithmeticError, RuntimeError) as exc:
        print(f"运行失败。{exc}", file=sys.stderr)
        return 2
    return 0
