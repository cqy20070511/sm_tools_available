"""Offline readers for the two packaged Skill libraries. No JS evaluation or network."""
from __future__ import annotations

import base64
import gzip
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT/'app/web'


def packaged(name: str, prefix: str=''):
    path = WEB/name
    if path.resolve() != path:
        raise ValueError('Unexpected bundle path')
    source = path.read_text('utf-8-sig').strip()
    if not source.startswith(prefix) or not source.endswith(';'):
        raise ValueError('Invalid bundle. Run tools/build_workflows.py.')
    return json.loads(source[len(prefix):-1])


def payload(filename):
    raw = base64.b64decode(packaged(filename), validate=True)
    return json.loads(gzip.decompress(raw))


@lru_cache(maxsize=1)
def records():
    records = {}
    for file, prefix, origin in (('workindex.js','const workSkills=','workbench'),
                                 ('skillindex.js','const gitSkills=','github')):
        for s in packaged(file, prefix):
            name = s['id']
            key = 'skill:'+name
            if key in records:
                raise ValueError('Duplicate skill: '+name)
            records[key] = dict(id=key, kind='skill', title=s['title'], summary=s['desc'],
                origin=origin, group=s['group'], source=s.get('url') or s['folder']+'/SKILL.md',
                version=s.get('sha') or s.get('version'), license=s.get('license'),
                needs=s.get('need'), verification=s.get('check'), deliverables=s.get('deliver'),
                keywords=' '.join([name,s['group'],s['repo'],*(s.get('focus') or [])]),
                entry=name+'/SKILL.md', file_count=s['count'])
    return records


@lru_cache(maxsize=1)
def all_files():
    native, external = payload('workpayload.js'), payload('skillpayload.js')
    result = {}
    for key, record in records().items():
        name = key.partition(':')[2]
        if record['origin']=='workbench':
            bundle = native[name]
            if record['version']!=bundle['version']:
                raise ValueError('Skill manifest out of date. Run tools/build_workflows.py.')
            files = {name+'/'+k: (base64.b64decode(v, validate=True) if k.endswith('.pdf')
                                  else v.encode('utf8')) for k,v in bundle['files'].items()}
        else:
            # Some GitHub packs also need sibling folders, such as paper-policy/.
            files = {k:base64.b64decode(v,validate=True) for k,v in external[name].items()}
        if record['entry'] not in files or len(files)!=record['file_count']:
            raise ValueError(f'Incomplete Skill: {name}')
        result[key] = files
    return result


def files(item_id):
    return all_files()[item_id]


def file_path(item_id: str, name: str) -> str:
    file_map = files(item_id)
    return name if name in file_map else item_id.split(':',1)[1]+'/'+name


@lru_cache(maxsize=1)
def searchable():
    output = {}
    for key, entries in all_files().items():
        entry = records()[key]['entry']
        output[key] = (' '.join(entries)+' '+entries[entry].decode('utf8','replace')).casefold()
    return output
