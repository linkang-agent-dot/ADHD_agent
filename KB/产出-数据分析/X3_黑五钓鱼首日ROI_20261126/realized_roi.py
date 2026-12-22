import collections
import json
import sys
from decimal import Decimal as D
from pathlib import Path

root = Path(sys.argv[1])
out = Path(__file__).parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


val = {**read(root/'sources/per_bait/官方完整道具价值摘录.json'),
       **read(root/'sources/per_bait/整活动价值复核.json')['valuations']}
src = collections.defaultdict(collections.Counter)
for r in read(out/'scope_check.json'):
    if r['typ'] == 'unmatched' and r['asset_id'] in ('Item_52003', 'Item_180112'):
        src['atlas'][r['asset_id'].split('_')[-1]] += int(r['qty'])
for r in read(out/'asset_group.json'):
    if (r['reason_id'], r['change_type']) == ('activity_exchange', '1'):
        src['exchange'][r['asset_id'].split('_')[-1]] += int(r['qty'])
for r in read(out/'activity_rewards.json'):
    if r['cfg'] in ('10072107', '10072111'):
        src[{'10072107': 'bp', '10072111': 'puzzle'}[r['cfg']]][r['k'].split('_')[-1]] += int(r['qty'])
for r in read(out/'buyer_rank_reward.json'):
    src['rank'][r['asset_id'].split('_')[-1]] += int(r['qty'])

model = read(out/'roi_cohorts_summary.json')
scope = read(out/'scope_check.json')
spend = round(D(str(model['total']['spent'])), 2)
assert spend == D('8624.10')
values = {}
rewards = {}
for label, items in src.items():
    total = D(0)
    details = []
    for aid, qty in items.items():
        price = val.get(aid, {}).get('gems')
        usd = (D(str(price)) * qty / 500
               if isinstance(price, (int, float)) and aid not in ('9201070', '9201071', '9201077') else None)
        if usd is not None:
            total += usd
        details.append(dict(item=aid, quantity=qty, unit_gems=price, known_usd=str(usd) if usd is not None else None))
    values[label] = total
    rewards[label] = dict(known_usd=str(total), details=details)

assert src['atlas']['52003'] == 3445 and src['atlas']['180112'] == 168
assert src['exchange']['180112'] == 196 and src['puzzle']['180112'] == 22 and src['rank']['15191'] == 9
assert sum(src[k]['180112'] for k in src) == 386
assert sum(src[k]['52003'] for k in src) == 3951
assert round(sum(values.values(), D(0)), 2) == D('47635.84'), values
summary = dict(cash_spend=str(spend), users=model['total']['users'], orders=490,
               bait=model['total']['bait'], coin_actual=model['total']['coins'],
               coin_estimate=model['total']['expected'],
               catch_bait_refund=sum(a['qty'] for a in scope if a['asset_id']=='Item_9201070' and a['typ']=='unmatched'),
               catch_bait_refund_design=model['total']['rebait_model'],
               coins_redeemed=model['total']['redeemed'], coins_from_daily_supply=model['total']['grant_coin_other'],
               coin_flow_remainder=model['total']['coins']+model['total']['grant_coin_other']-model['total']['redeemed'],
               realized=rewards, realized_core_usd=str(values['atlas']+values['exchange']),
               realized_core_roi=str((values['atlas']+values['exchange'])/spend),
               realized_all_usd=str(sum(values.values(), D(0))), realized_all_roi=str(sum(values.values(), D(0))/spend))
(out/'realized_roi_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print({k:v for k,v in summary.items() if k != 'realized'})
print({k:v['known_usd'] for k,v in rewards.items()})
