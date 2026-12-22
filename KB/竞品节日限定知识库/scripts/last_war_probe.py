"""Bounded inspection of Last War holiday tables. Does not infer live operation."""
import csv
import json
import re
from pathlib import Path

ROOT = Path('D:/gamelab_cache/last_war/probe_20261116')
meta = json.loads((ROOT / 'package_tables_meta.json').read_text(encoding='utf-8'))
print('META', json.dumps({k: v for k, v in meta.items() if k not in ('tables', 'foot', 'curated')}, ensure_ascii=False)[:5000])


def rows(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        output = list(reader)
        print('TABLE', name, 'ROWS', len(output), 'COLUMNS', reader.fieldnames[:30])
        return output


activities = rows('activity.csv')
columns = ['id', 'name', 'desc1', 'desc', 'desc3', 'type', 'recharge', 'onoff', 'timeType',
           'para1', 'para2', 'para3', 'para4', 'pretime', 'limitTime', 'tableInfo',
           'festivalEntrance', 'festival_interface_config', 'special_reward', 'reward_goods', 'delete_activity_item']
selected = [r for r in activities if r['id'] in ('99108', '99109', '99110', '99111', '99112')]
print('THANKSGIVING_ACTIVITIES', json.dumps([{k: r.get(k) for k in columns if r.get(k)} for r in selected], ensure_ascii=False, indent=2))
for name in ('goods.csv', 'item.csv'):
    data = rows(name)
    picked = [r for r in data if r.get('id') in ('654101', '654102', '654103', '610176', '654107')]
    print('TARGET_ITEMS', json.dumps(picked, ensure_ascii=False, indent=2)[:7500])

for name in ('goods_sources.csv', 'goods_skin.csv'):
    data = rows(name)
    matches = [r for r in data if any('610176' in str(v) for v in r.values())]
    print('RELATED', name, json.dumps(matches[:12], ensure_ascii=False, indent=2))

ev = Path(__file__).resolve().parent.parent / 'evidence/20261116'
listing = json.loads((ev / 'tables_raw_last_war.json').read_text(encoding='utf-8'))
print('NEXT_TABLE_NAMES', [r['name'] for r in listing['items'] if re.search('drop|reward|price|recharge|gift|mall|world_skin', r['name'], re.I)][:65])
