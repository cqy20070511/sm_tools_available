"""Read paths only. Run on an extracted manifest or research snapshot."""
import argparse
import json
from pathlib import Path


def text_list(data, key):
    values = data.get(key, [])
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f'{key} 必须为字符串数组，不能含空白条目。')
    return values


def inventory(source):
    source = source.resolve()
    data = json.loads(source.read_text('utf-8-sig'))
    if not isinstance(data, dict):
        raise ValueError('请提供 JSON 对象格式的任务包清单或研究档案。')
    if data.get('schema') == 'mcm-research/v1':
        if not isinstance(data.get('resources'), list):
            raise ValueError('研究档案必须包含 resources 数组。请重新导出完整档案。')
        names = text_list(data, 'filenames')
        print('档案仅记文件名，另行核对', len(names), '项，引用', len(data['resources']), '项')
        return 0

    files = text_list(data, 'files')
    if not files:
        raise ValueError('任务包清单需要非空的 files 数组。')
    paths = set(files + text_list(data, 'inputs'))
    steps = data.get('steps', [])
    if not isinstance(steps, list):
        raise ValueError('steps 必须是数组。')
    for i, step in enumerate(steps):
        path = step.get('path') if isinstance(step, dict) else None
        if not isinstance(path, str) or not path.strip():
            raise ValueError(f'steps[{i}].path 必须是非空路径。')
        paths.add(path)

    bad = text_list(data, 'missing').copy()
    for name in paths:
        path = (source.parent / name).resolve()
        if not path.is_relative_to(source.parent) or not (path.is_dir() if name.endswith('/') else path.is_file()):
            bad.append(name)
    print('清单文件数', len(files), '缺失或路径异常', len(bad))
    for name in sorted(bad):
        print(name)
    return int(bool(bad))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='manifest.json 或研究档案 JSON')
    args = parser.parse_args()
    try:
        raise SystemExit(inventory(args.source))
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(f'请检查任务包清单或研究档案。{exc}')
