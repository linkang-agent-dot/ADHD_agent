"""Inspect typed Infinity Kingdom CSV fields and @ localization keys."""
import csv
import json
from pathlib import Path

BASE = Path('D:/gamelab_cache/infinity_kingdom/probe_20261116')

def rows(name):
    with (BASE / 'tables' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))

def table(name):
    return {r['id']: r for r in rows(name)}

def language():
    with (BASE / 'lang/rec_language_zh.csv').open(encoding='utf-8-sig', newline='') as h:
        return {r['key']: r['value'] for r in csv.DictReader(h)}

def show(label, value, limit=1500):
    print(label, json.dumps(value, ensure_ascii=False)[:limit])

if __name__ == '__main__':
    lang = language()
    for n in ['skinconfig', 'dressupconfig']:
        data = rows(n)
        show(n + ' shape', [len(data), data[:1]])
        for row in data:
            labels = {k:lang[v] for k,v in row.items() if k in ['name','info','useDes'] and v in lang}
            if any(any(t in v for t in ['圣诞','感恩','万圣','南瓜','周年']) for v in labels.values()):
                show(n, {k:v for k,v in row.items() if k in ['id','itemId','timeLimitItemId','unLockType','type','combine','name','info']} | {'text': labels})
    for row in rows('activityconfig'):
        if any(t in row['name'] for t in ['节','庆','蛋糕','装扮','圣诞','万圣']):
            show('activity', {k:v for k,v in row.items() if k in ['id','name','resPackage','panelName','fesComBindClassName','openId']})
