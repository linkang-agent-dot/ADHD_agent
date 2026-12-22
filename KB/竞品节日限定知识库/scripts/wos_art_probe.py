"""Join separately versioned WOS skin, resource, item and locale rows for art indexing."""
import csv
import json
import re
import sys
from pathlib import Path

BASE = Path(r'D:\gamelab_cache\art_inventory_20261117\wos_134_tables')


def rows(name):
    with (BASE/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    lang = {r['key']: r['text'] for r in rows('lang_zh_cn.csv')}
    resources = {r['id']: r for r in rows('skin_resources.csv')}
    items = {r['id']: r for r in rows('item_config.csv')}
    types = {r['id']: r for r in rows('skin_type.csv')}
    records = []
    for skin in rows('skin_config.csv'):
        res = resources.get(skin['id'])
        if not res or skin['skin_type'] not in ['1', '2']:
            continue
        name = lang.get(res['skin_name'], res['skin_name'])
        item = items.get(skin['permanent_item'])
        item_name = lang.get(item['name'], item['name']) if item else ''
        text = name + ' ' + item_name + ' ' + json.dumps(res, ensure_ascii=False)
        if not re.search('圣诞|万圣|感恩|中秋|复活|春节|新春|情人|周年|南瓜|halloween|christmas|thanksgiving|moonfestival|easter', text, re.I):
            continue
        matches = []
        for gift in rows('gift_config.csv'):
            reward = json.loads(gift['gift_reward'])
            if isinstance(reward, list) and len(reward) % 2 == 0 and all(not isinstance(v, (dict, list)) for v in reward):
                for i in range(0, len(reward), 2):
                    if str(reward[i]) == skin['permanent_item']:
                        matches.append({'gift': gift, 'item_count': reward[i+1]})
        records.append({'version_scope': 'gamelab folder raw_1.34.19; isolated from prior 1.33.9 report',
                        'id': skin['id'], 'name': name, 'category': lang.get(types[skin['skin_type']]['name']),
                        'permanent_item': item_name, 'description': lang.get(item['desc'], item['desc']) if item else '',
                        'skin': skin, 'resource': res, 'item': item, 'direct_gift_rows': matches})
    out = BASE.parent/'wos_seasonal_skin_chains.json'
    out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'count': len(records), 'types': {k: lang.get(v['name']) for k,v in types.items()},
                      'records': [{'id': r['id'], 'name': r['name'], 'category': r['category'],
                                   'item': r['permanent_item'], 'item_id': r['skin']['permanent_item'],
                                   'model': r['resource']['module_id'], 'furnace': r['resource']['furnace_module_id'],
                                   'direct_gift_rows': len(r['direct_gift_rows'])} for r in records]}, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
