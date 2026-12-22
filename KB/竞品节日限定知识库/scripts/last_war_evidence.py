"""Resolve the 2024 Thanksgiving config chain into a small evidence JSON."""
import csv
import json
import re
from pathlib import Path

ROOT = Path('D:/gamelab_cache/last_war/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'LastWar'
OUT.mkdir(exist_ok=True)
lang = json.loads((ROOT / 'lang/zh_CN.json').read_text(encoding='utf-8'))
assert isinstance(lang, dict) and isinstance(lang.get('item_name610176'), str)


def rows(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def subset(record, keys):
    return {k: record[k] for k in keys if record.get(k) not in ('', '{}', None)}


result = {}
keys = ['item_name610176', 'item_desc610176', 'item_name654101', 'item_desc654101',
        'item_name654102', 'item_desc654102', 'item_name654103', 'item_desc654103',
        'item_name654107', 'item_desc654107', 'item_name654105', 'item_name653052',
        'item_name707601', 'item_desc707601', 'item_name520105', 'item_desc520105']
keys += ['activity_' + field + '_' + str(i) for field in ('name', 'desc') for i in range(99108, 99113)]
result['language'] = {k: lang.get(k) for k in keys}
result['language_rule_candidates'] = {k: v for k, v in lang.items()
                                      if k.startswith('thxgiv_') and re.search(r'rule|tips|desc|explain', k, re.I)}
result['rewards'] = [subset(r, ['id', 'rate', 'item', 'num', 'resource_item_rate', 'resource_rate', 'extraRewardId'])
                     for r in rows('reward.csv') if r['id'].startswith('27925')]
result['bp'] = [r for r in rows('battlepass_v2.csv') if r['type'] == '99109']
result['activities'] = [subset(r, ['id', 'name', 'desc1', 'type', 'timeType', 'para1', 'para2',
                                   'tableInfo', 'tableInfoType', 'festivalEntrance', 'recharge', 'delete_activity_item', 'para_3'])
                        for r in rows('activity.csv') if r['id'] in ('99108', '99109', '99110', '99111', '99112')]
convert_group = next(r.get('tableInfoType') for r in result['activities'] if r['id'] == '99111')
result['converts'] = [r for r in rows('activity_convert.csv') if convert_group and r['type'] == convert_group]
result['exchange_candidates'] = [subset(r, ['id', 'desc_activity_name', 'type', 'buy_times', 'product_id_google',
                                          'product_id_ios', 'dollar', 'price', 'gold_doller', 'recharge_point',
                                          'item', 'item_first', 'reward', 'name', 'description', 'group', 'condition',
                                          'condition_or', 'start', 'end']) for r in rows('exchange.csv')
                                 if re.search(r'99109|感恩|thxgiv|654103|610176', json.dumps(r, ensure_ascii=False))]
result['related_goods'] = [subset(r, ['id', 'type', 'para1', 'para2', 'use', 'name', 'description',
                                      'linked_item', 'time', 'overdue', 'recycled_item']) for r in rows('goods.csv')
                            if r['id'] in ('610176', '654101', '654102', '654103', '654107', '707601', '520105')]
(OUT / 'evidence_chain.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
for key in ('activities',):
    value = result[key]
    print(key, 'COUNT', len(value), json.dumps(value, ensure_ascii=False, indent=2)[:7000])
print('EXTRA_NAMES', json.dumps({k: result['language'][k] for k in ('item_name707601', 'item_desc707601', 'item_name520105', 'item_desc520105')}, ensure_ascii=False))
reward_by_id = {r['id']: r for r in result['rewards']}
print('BP_REWARD_ITEMS', json.dumps([{k: r.get(k) for k in ('level', 'free_reward', 'pay_reward')} | {'free': reward_by_id.get(r['free_reward']), 'pay': reward_by_id.get(r['pay_reward'])} for r in result['bp'] if r['level'] in ('1', '5', '10', '15', '20')], ensure_ascii=False, indent=2))
