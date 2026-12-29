"""Print claims without a located, read source. No network requests."""
import argparse
import csv
from collections import defaultdict


def coverage(stream):
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    location = ('source', 'version', 'locator', 'scope')
    missing = [k for k in ('claim_id', 'claim', 'status', *location) if k not in fields]
    if missing:
        raise ValueError('请按 assets/sources.csv 补齐缺列 ' + ', '.join(missing))
    if len(fields) != len(set(fields)) or any(not k.strip() for k in fields):
        raise ValueError('请删除重复或空白的列名。')
    evidence = defaultdict(set)
    labels = {}
    for row in reader:
        if None in row:
            raise ValueError(f'第 {reader.line_num} 行字段过多，含逗号的单元格应加双引号。')
        key = (row['claim_id'] or '').strip()
        claim = (row['claim'] or '').strip()
        if not key or not claim or labels.setdefault(key, claim) != claim:
            raise SystemExit(f'编号或主张冲突，行 {reader.line_num}')
        bucket = evidence[key]
        if row['status'] == 'read' and all((row[k] or '').strip() for k in location):
            bucket.add(row['source'].strip())
    return evidence


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', help='UTF-8 引用台账，表头见 assets/sources.csv')
    args = parser.parse_args()
    try:
        with open(args.csv, encoding='utf-8-sig', newline='') as stream:
            evidence = coverage(stream)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(f'无法读取引用台账。{exc}')
    if not evidence:
        raise SystemExit('请在表头下填写至少一项主张和来源。')
    for key, sources in evidence.items():
        print(key, '有定位的来源数', len(sources))
    raise SystemExit(int(not all(evidence.values())))
