"""Run 'python -m lab --help' in the project root."""
import argparse
import json
from pathlib import Path

from . import analyze, inspect_table


def main():
    parser = argparse.ArgumentParser(description="实验数据与预测结果复核")
    parser.add_argument("path", type=Path, help="CSV、TSV 或 XLSX 文件")
    parser.add_argument("--inspect", action="store_true", help="只显示工作表、表头、来源信息")
    parser.add_argument("--out", type=Path, default=Path("output/lab"), help="输出目录")
    for key, note in (("sheet","XLSX 工作表名称"), ("group","分组字段"), ("target","汇总的数值列"),
                      ("actual","实测值"), ("predicted","模型预测"), ("baseline","基线预测"),
                      ("time-col","时间列"), ("unit","结果单位，例如 m")):
        parser.add_argument("--"+key, default="", help=note)
    args = vars(parser.parse_args())
    path, folder, preview = args.pop("path"), args.pop("out"), args.pop("inspect")
    try:
        if preview:
            print(json.dumps(inspect_table(path, args["sheet"]), indent=2, ensure_ascii=False))
            return
        report = analyze(path, folder, **args)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(report["markdown"].split("\n")[2])
    print("\n".join(report["files"]))


if __name__ == "__main__":
    main()
