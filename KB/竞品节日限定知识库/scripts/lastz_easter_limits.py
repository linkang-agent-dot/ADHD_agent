"""Retain why Last Z Easter cannot yet support a complete limited-reward case."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path('D:/gamelab_cache/lastz/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'LastZ'
def rows(name):
    return list(csv.DictReader((BASE / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='')))
meta = json.loads((BASE / 'package_tables_meta.json').read_text(encoding='utf-8'))
lang = json.loads((BASE / 'lang/zh_CN.json').read_text(encoding='utf-8'))
panels = [r for r in rows('activity_panel') if r['id'] in ['498242', '498243', '498246', '498247']]
bp = [r for r in rows('battlepass') if r['activity_panel_Id'] in ['498242', '498246']]
assert len(bp) == 14 and all(not r['free_item'] and not r['pay_item'] for r in bp)
assert all(len([r for r in bp if r['activity_panel_Id'] == aid]) == 7 for aid in ['498242', '498246'])
note = meta['tables']['curated/pay_battlepass_levels']['note']
assert '服务端奖励 id' in note and '表里没有奖励内容' in note and '价格由服务端下发' in note
shops = [r for r in rows('aps_shop') if r['activity_id'] in ['498243', '498247']]
assert len(shops) == 70
goods = {r['id']: r for r in rows('goods')}
proof = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'INSUFFICIENT_FOR_NEW_CASE',
         'version': meta['source'], 'panels': panels, 'battlepass_rows': bp, 'metadata_reward_boundary': note,
         'shop_rows': shops, 'shop_goods_names': {r['goods']: lang.get(goods[r['goods']]['name']) for r in shops},
         'coin': {'id': 242053, 'name': lang[goods['242053']['name']], 'description': lang[goods['242053']['description']]},
         'limits': ['two seven-row passes do not reveal the free/paid reward payloads',
                    'do not guess cash price, limited appearance or full free currency income',
                    'shop has 35 rows per activity; daily three selection logic and all limits unresolved',
                    'generic gift/gift_reward tables are unrelated; not substituted for service reward IDs']}
(OUT / 'easter_probe_limits.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'result': proof['result'], 'battlepass_rows': len(bp), 'shop_rows': len(shops), 'new_case_added': False}, ensure_ascii=False))
