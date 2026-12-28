"""Read the general method notes without importing any of the worked examples."""
from pathlib import Path
import re

FIELDS={'?':'title','>':'idea',':':'symbols','!':'check','+':'cn','~':'en','%':'ask'}

def principles(directory=None):
    directory=directory or Path(__file__).resolve().parents[1]/'methods/principles'
    result={}
    for path in sorted(directory.glob('*.txt')):
        lesson=None
        for line,s in enumerate(path.read_text('utf-8-sig').splitlines(),1):
            s=s.strip()
            if not s:continue
            where=f'{path.name} L{line}'
            if s.startswith('@'):
                key=s[1:].strip()
                if not re.fullmatch('[a-z][a-z0-9_]*',key) or key in result:raise ValueError(where+' 编号无效或重复 '+key)
                lesson=result[key]={'steps':[]}
                continue
            if lesson is None:raise ValueError(where+' 缺少算法编号')
            kind,body=s[0],s[1:].strip()
            if kind in FIELDS:
                k=FIELDS[kind]
                if k in lesson:raise ValueError(where+' 重复字段 '+k)
                lesson[k]=[x.strip() for x in body.split('|') if x.strip()] if k=='ask' else body
            elif kind=='#':
                lesson['steps'].append({'title':body,'blocks':[]})
            else:
                if not lesson['steps']:raise ValueError(where+' 缺少小节标题')
                lesson['steps'][-1]['blocks'].append({'math':body} if kind=='=' else {'text':s})
    for key,d in result.items():
        for k in FIELDS.values():
            if not d.get(k):raise ValueError(f'{key} 缺少 {k}')
        if not d['steps'] or any(not step['blocks'] for step in d['steps']):raise ValueError(f'{key} 空白小节')
    return result
