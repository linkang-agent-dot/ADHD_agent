"""Bounded inspection of Police Chief English language and raw CSV tables."""
import csv
import json
from pathlib import Path

BASE = Path('D:/gamelab_cache/police_chief/probe_20261116')

def rows(name):
    with (BASE / 'tables' / f'{name}.csv').open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))

def table(name):
    return {r['id']: r for r in rows(name)}

def language():
    return json.loads((BASE / 'lang/en_us.json').read_text(encoding='utf-8'))

def show(k, value, limit=1400):
    print(k, json.dumps(value, ensure_ascii=False)[:limit])

if __name__ == '__main__':
    lang = language()
    for name in ['activity_festival_output_config', 'activity_collection_config', 'activity_collection_group', 'activity_collection_props', 'setting_skin']:
        show(name + ' first', rows(name)[:1])
    for n in ['setting_skin', 'item', 'activity']:
        for row in rows(n):
            labels = {k: lang[v] for k, v in row.items() if v in lang and k in ['name', 'desc', 'description', 'title']}
            if any(any(t in v.lower() for t in ['halloween', 'christmas', 'thanksgiving', 'pumpkin']) for v in labels.values()):
                show(n + ':' + row.get('id', '?'), {'fields': {k:v for k,v in row.items() if v and k in ['id','name','type','skin_type','item','item_id','activity_id','config','group','group_id','extra_param']}, 'text':labels})
