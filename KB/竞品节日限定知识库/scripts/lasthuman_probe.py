"""Inspect selected fields from the 2.50.15 static CSV snapshot."""
import csv
import json
from pathlib import Path

BASE = Path('D:/gamelab_cache/Last_Human/probe_20261116')

def rows(name):
    with (BASE / 'tables' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))

def table(name):
    return {r['id']: r for r in rows(name)}

def language():
    return json.loads((BASE / 'lang/ChineseSimplified.json').read_text(encoding='utf-8'))

def show(k, value):
    print(k, json.dumps(value, ensure_ascii=False)[:2000])

if __name__ == '__main__':
    lang = language()
    show('panel sample', rows('activity_panel')[:1])
    for n in ['heros_skin', 'goods', 'activity_panel']:
        for row in rows(n):
            labels = {k: lang[v] for k, v in row.items() if v in lang and k in ['skin_name', 'name', 'desc', 'title', 'activity_name', 'activity_des']}
            if any(any(t in v for t in ['圣诞', '感恩', '万圣', '南瓜', '劳拉']) for v in labels.values()):
                show(n + ':' + row['id'], {'row': row, 'text': labels})
    for k in ['914017', '914018', '914019', '914020', '914021', '914022', '914023', '914024']:
        show(k, lang.get(k))
