"""Check SS 2025 Christmas exchange payloads separately from stale descriptions/red packets."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path('D:/gamelab_cache/State_of_Survival/probe_20261116/tables')
OUT = Path(__file__).resolve().parent.parent / 'StateOfSurvival'
def rows(name):
    return list(csv.DictReader((BASE / (name + '.csv')).open(encoding='utf-8-sig', newline='')))
def table(name):
    return {r['InternalId']: r for r in rows(name)}
groups = table('activity_festival_christmas_lottery_group')
group = groups['70000014']; assert group['Id'] == 'activity_2025christmas_lottery_group'
items = table('itemlist'); dress = rows('dress_up_main')
exchange = table('activity_festival_christmas_lottery_exchange')
chosen = []
for eid, iid, cost, name, did in [('70100064', 206624, 3000, '圣诞与雪之梦', '29200420'), ('70100065', 206625, 1500, '冰雪圆舞曲', '29200421'), ('70100066', 206626, 750, '雪人城堡', '29200422')]:
    assert int(eid) in json.loads(group['ExchangeRewardId'])
    row = exchange[eid]
    assert json.loads(row['ItemId']) == [{'i_id': 204913, 'num': cost}]
    assert json.loads(row['RewardId']) == [{'i_id': iid, 'num': 1}]
    assert row['Limit'] == '1' and row['SeenOrNot'] == '1'
    item = items[str(iid)]
    assert name in item['Name_zh'] and '永久' in item['Name_zh']
    target = [d for d in dress if d['Id'] == item['Para1']]
    assert len(target) == 1 and target[0]['InternalId'] == did
    assert iid in json.loads(target[0]['Item'])
    chosen.append({'exchange': row, 'item': item, 'dress': target[0]})
assert json.loads(group['RewardDisplay']) == [206624, 206625, 206626]
assert group['LotteryItem'] == items['204912']['Id']
assert group['ExchangItem'] == items['204913']['Id']
assert '每次点亮都会获得1个' in group['PreviewDesc_zh']
assert '圣诞水晶城' in group['Desc_zh'] and '圣诞与雪之梦' not in group['Desc_zh']
red = table('activity_festival_christmas_lottery_red_packet')['70300002']
assert red['TaskGroupId'] == group['Id']
assert group['DailyLimitNum'] == '20' and red['DailyLimitNum'] == '30'
assert json.loads(group['EnvelopeTrigger']) == [206624, 206625, 206626]
assert json.loads(red['EnvelopeTrigger']) == [202051, 202201]
assert group['RedPoolGroupId'] == 'drop_group_red_pack_2020christmas'
assert red['RewardsPoolGroupId'] == 'drop_group_red_pack_2025christmas'
ui = next(r for r in rows('activity_red_packet_ui_group') if r['Id'] == group['UiControl'])
assert ui['RedPacketUiVersion'] == 'christmas2020'
platform = table('iap_platform')
packs = [r for r in rows('iap_festival_christmas_lottery_star') if r['ActivityGroup'] == '70000014']
assert len(packs) == 7
counts = [next(x['num'] for x in json.loads(r['RewardItem']) if x['i_id'] == 204912) for r in packs]
prices = [platform[r['PayId']]['DefaultPrice'] for r in packs]
assert counts == [12, 10, 20, 35, 85, 160, 160]
assert prices == ['4.99', '4.99', '9.99', '19.99', '49.99', '99.99', '99.99']
proof = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS_WITH_GAPS',
         'version': '1.27.200 / 5155 / config1793005693', 'group': group, 'exchanges': chosen,
         'tokens': [items['204912'], items['204913']], 'red_packet': red, 'red_ui': ui,
         'packages': [{'row': r, 'star_count': c, 'default_price': p, 'pay_id': r['PayId']} for r, c, p in zip(packs, counts, prices)],
         'limits': ['actual rule description names differ from payload names', 'red packet daily cap, trigger items and pool differ between tables; effective reading path unresolved',
                    'currency of DefaultPrice not verified', 'no full free income, server draw algorithm, actual red-packet or exchange grant',
                    '2025 group and 2022 resource names do not establish a live rerun schedule']}
(OUT / 'christmas_exchange_evidence.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'result': proof['result'], 'exchange_costs': [3000, 1500, 750], 'permanent_skins': 3, 'packages': len(packs), 'limits': proof['limits']}, ensure_ascii=False))
