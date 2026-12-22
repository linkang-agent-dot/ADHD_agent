"""Inspect exact spring cosmetic reward membership, preserving distinct item types."""
import csv
import json
from pathlib import Path

BASE=Path('D:/gamelab_cache/tiles_survive/probe_20261116')
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
items={r['InternalId']:r for r in rows('itemlist')}
platforms={r['InternalId']:r for r in rows('iap_platform')}
groups=rows('iap_package_group');lang=json.loads((BASE/'lang/zh-CN.json').read_text(encoding='utf-8'))
matches=[];blank_payloads=set();nonarray_payloads=set()
for target in ['209427','209428','209429']:
    offers=[]
    for pack in rows('iap_package'):
        if not pack['RewardItem'].strip():
            blank_payloads.add(pack['InternalId']);continue
        rewards=json.loads(pack['RewardItem'])
        if not isinstance(rewards,list):
            nonarray_payloads.add(pack['InternalId']);continue
        if not any(str(z.get('i_id'))==target for z in rewards):continue
        linked=[g for g in groups if int(pack['InternalId']) in json.loads(g['PackageId'] or '[]')]
        offers.append({'package':pack,'platform':platforms.get(pack['PayId']),'groups':linked})
    item=items[target]
    matches.append({'item':item,'name':lang.get(item['Name'],item['Name']),
        'description':lang.get(item['Description'],item['Description']),'offers':offers})
(BASE/'spring_cosmetic_sources.json').write_text(json.dumps({'matches':matches,
    'blank_reward_payload_rows':sorted(blank_payloads),'nonarray_payload_rows':sorted(nonarray_payloads),
    'limitation':'empty fields do not prove no server-supplied reward'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'item':m['item']['InternalId'],'type':m['item']['Type'],'name':m['name'],
    'offers':len(m['offers']),'sample':[{'package':o['package']['InternalId'],
        'price':o['platform']['DefaultPrice'] if o['platform'] else None,
        'group_names':[lang.get(g['Name'],g['Name']) for g in o['groups'][:2]]} for o in m['offers'][:3]]}
    for m in matches],ensure_ascii=False))
