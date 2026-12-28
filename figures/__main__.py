"""Offline MCM figure renderer. Usage: python -m figures --list"""
import argparse
import json
import sys

from ._core import BASE, CHARTS, STYLES, render_chart


def main():
    parser = argparse.ArgumentParser(description="美赛科研绘图。默认输出 PNG、PDF、SVG 和 JSON 记录。")
    parser.add_argument("csv", nargs="?", help="输入数据路径")
    parser.add_argument("--chart", choices=CHARTS, default="line", help="图型")
    parser.add_argument("--style", choices=STYLES, default=None, help="风格，默认 journal")
    parser.add_argument("--out", default="output/figures", help="输出目录")
    parser.add_argument("--stem", help="输出文件名，不带路径及扩展名")
    parser.add_argument("--map", action="append", nargs="+", metavar="KEY=COLUMN", help="映射字段，可多次传入")
    parser.add_argument("--title", help="图内标题")
    parser.add_argument("--xlabel", help="横轴标签")
    parser.add_argument("--ylabel", help="纵轴标签")
    parser.add_argument("--note", help="图内脚注")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--paper", action="store_true", help="大字版，源图文字至少 12.5 pt，另给插入宽度参考")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--list", action="store_true", help="列出图型及风格")
    modes.add_argument("--describe", action="store_true", help="查看选定图型的字段与样例")
    modes.add_argument("--demo", action="store_true", help="用所选图型的内置样例数据出图")
    args = parser.parse_args()
    if args.list:
        print("图型")
        for c in CHARTS.values():
            print(f"  {c['id']:14s}  {c['name']}  {c['description']}")
        print("\n风格")
        for s in STYLES.values():
            print(f"  {s['id']:14s}  {s['name']}  {s['description']}")
        return
    c = CHARTS[args.chart]
    if args.describe:
        print(json.dumps(c, ensure_ascii=False, indent=2))
        return
    if args.demo and args.csv:
        parser.error("--demo 与自选 CSV 二选一。")
    if not args.demo and not args.csv:
        parser.error("请选择 CSV 路径，或传入 --demo。")
    mapping = None
    if args.map:
        mapping = {}
        for block in args.map:
            for pair in block:
                if "=" not in pair:
                    parser.error(f"映射项 {pair} 格式应为 字段键=表头。")
                key, col = pair.split("=", 1)
                if key in mapping:
                    parser.error(f"字段键 {key} 被重复赋值。")
                mapping[key] = col
    elif args.demo:
        mapping = c["mapping"]
    csv_path = BASE.parent / c["sample"] if args.demo else args.csv
    style = args.style or (c["example"] if args.demo else "journal")
    labels = {k: getattr(args, k) if getattr(args, k) is not None else (c[k] if args.demo else "")
              for k in ("title", "xlabel", "ylabel", "note")}
    try:
        result = render_chart(csv_path, args.out, args.chart, style, mapping, **labels,
                              stem=args.stem or f"{args.chart}-{style}", dpi=args.dpi, paper=args.paper)
    except (ValueError, OSError) as err:
        parser.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    with open(result["meta"], encoding="utf-8") as f:
        for warning in json.load(f)["warnings"]:
            print("提示", warning, file=sys.stderr)


if __name__ == "__main__":
    main()
