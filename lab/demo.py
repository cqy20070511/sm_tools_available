"""Walk-forward monthly water-level illustration from the archived 2024 ICM D workbook."""
from __future__ import annotations

import argparse
import csv
import io
from decimal import Decimal
from pathlib import Path

from . import analyze
from ._read import load

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "corpus" / "raw" / "2024_Problem_D_Great_Lakes.xlsx"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
OPTIONS = dict(group="season", target="actual", actual="actual", predicted="predicted",
               baseline="baseline", time_col="date", unit="m")


def derive(source=SOURCE):
    frame, info, _ = load(source, "Lake Ontario")
    if not set(["Year", *MONTHS]).issubset(frame.columns):
        raise ValueError("Lake Ontario 工作表字段变化，请核实。")
    levels = {}
    for _, row in frame.iterrows():
        for m, name in enumerate(MONTHS):
            t = int(row["Year"]) * 12 + m
            if t in levels:
                raise ValueError("年和月发生重复，请核实。")
            levels[t] = Decimal(row[name])
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["date", "season", "actual", "predicted", "baseline"])
    for t in range(2017 * 12, 2023 * 12):
        y, m = divmod(t, 12)
        season = ["DJF", "MAM", "JJA", "SON"][((m+1)%12)//3]
        # Only the prior month's level and historical same-month increments are available at the origin.
        baseline = levels[t-1]
        change = sum(levels[t-12*k] - levels[t-12*k-1] for k in range(1, 11)) / 10
        writer.writerow([f"{y}-{m+1:02d}-01", season, f"{levels[t]:.2f}",
                         f"{baseline + change:.3f}", f"{baseline:.2f}"])
    return buf.getvalue().encode("utf-8"), info["sha256"]


def main():
    parser = argparse.ArgumentParser(description="用 2024 D 题实测月水位复现预测评估流程")
    parser.add_argument("--out", type=Path, default=ROOT/"output"/"lab_example")
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args()
    data, digest = derive(args.source)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out/"lake_ontario.csv"
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError("目标目录中存在其他版本的演示数据，请另选输出位置。")
    else:
        with path.open("xb") as f:
            f.write(data)
    results = analyze(path, args.out/"results", **OPTIONS)
    print("输入工作簿 SHA-256", digest)
    print(results["english"])
    print(results["files"][0])


if __name__ == "__main__":
    main()
