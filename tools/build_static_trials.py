"""Refresh synthetic teaching examples after changing a Python template.

Run locally with the full workbench dependencies. Netlify copies the checked-in
snapshot directly, so no scientific packages or private data are needed there.
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def build():
    sys.path.insert(0, str(ROOT))
    from methods import catalog, example, run

    trials = {}
    for method_id, entry in catalog().items():
        if not entry.get('template'):
            continue
        params = example(method_id)
        output = run(method_id, params)
        trials[method_id] = dict(params=example(method_id), output=output)
    snapshot = json.dumps(trials, ensure_ascii=False, allow_nan=False, separators=(',', ':'))
    (ROOT / 'tools/static_trials.json').write_text(snapshot + '\n', encoding='utf-8', newline='\n')
    print(f'Prepared {len(trials)} synthetic trials.')


if __name__ == '__main__':
    build()
