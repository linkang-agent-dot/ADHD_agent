"""Inspect Foundation base tables while retaining Id/id and _grp fields."""
import json
from pathlib import Path

BASE = Path('D:/gamelab_cache/Foundation/probe_20261116')

def load(name):
    return json.loads((BASE / 'tables' / f'base.t_{name}.json').read_text(encoding='utf-8'))

def language():
    return json.loads((BASE / 'lang/new_zh-CN_new.json').read_text(encoding='utf-8'))

def flatten(value):
    if isinstance(value, dict):
        yield value
    elif isinstance(value, list):
        for child in value:
            yield from flatten(child)

def show(label, value, limit=1600):
    print(label, json.dumps(value, ensure_ascii=False)[:limit])

if __name__ == '__main__':
    lang=language()
    for name in ['festivals_center','festivals_activity_main','dress_up_main']:
        for row in load(name):
            text={k:lang[v] for k,v in row.items() if isinstance(v,str) and k in ['Name','LimitedTag','LimitedTagConten'] and v in lang}
            if any(t in str(row).lower() for t in ['christmas','thanksgiving','halloween']):
                show(name, {'row':row,'text':text},1900)
