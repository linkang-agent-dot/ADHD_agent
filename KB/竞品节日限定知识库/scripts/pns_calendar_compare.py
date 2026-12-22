"""Verify permanent calendar rewards, their product baselines and the Qixi choice box."""
import json
from datetime import datetime
from decimal import Decimal
from pns_probe import ROOT,OUT,rows

def keyed(name):return {r['id']:r for r in rows(name)}
boxes=keyed('christmasbox'); acts=keyed('christmasboxact'); items=keyed('item')
gifts=keyed('giftnormalbase'); grades=keyed('platformgrade')
rewards=keyed('christmasboxreward'); choices=rows('canchooseboxitem')
expect=[('3','72','24','31105138','701304','9999'),
    ('12','180','1','49045021','701411','499'),
    ('14','197','4','40305047','701412','1999'),
    ('26','281','4','49051101','701418','999')]
cases=[]
for bid,rid,day,iid,gid,money in expect:
    box=boxes[bid]; act=acts[box['actId']]; reward=rewards[rid]
    assert box['giftId']==gid and box['discGiftId']=='0' and act['discountDays']=='0'
    assert reward['boxId']==bid and reward['day']==day
    assert {'count':1,'id':int(iid),'type':9} in json.loads(reward['rewardStr'])
    grade=grades[gifts[gid]['gradeId']]
    assert grade['currency']=='USD' and grade['money']==money
    rule=act['activityDesTip']
    assert '购买' in rule and '补领' in rule and '停止' in rule
    days=sorted(int(r['day']) for r in rewards.values() if r['boxId']==bid)
    assert days==list(range(1,25)) if bid=='3' else days==list(range(1,8))
    assert '永久' in items[iid]['name']
    cases.append({'box':box,'activity':act,'reward':reward,'item':items[iid],
        'gift':gifts[gid],'grade':grade,'configured_days':len(days),
        'USD_fallback':str(Decimal(money)/100)})
for iid in ['49045021','49051101']:
    assert items[iid]['itemType']=='1099' and '聊天面板' in items[iid]['description']
selected=[r for r in choices if r['itemId']=='40305047']
assert {r['id'] for r in selected}=={'51022','51023'}
choice_rewards=[json.loads(r['rewards']) for r in selected]
assert {r['id'] for r in choice_rewards}=={30101449,30101450}
assert all(r['count']==1 and r['type']==9 for r in choice_rewards)
assert '选择一项奖励' in items['40305047']['description']
for iid in ['30101449','30101450']:
    assert items[iid]['itemType']=='300' and '永久激活' in items[iid]['description'] and '头像框' in items[iid]['description']
price=(ROOT/'code/buygiftdata.lua').read_text(encoding='utf-8')
assert '(kfd.money or 0)/100' in price and 'PlatFormUtil.curUtil.itemPrice[sku]' in price
proof={'version':'7.0.299 / 369 / VersionTime7.2.654','calendar_cases':cases,
    'qixi_choice_rows':selected,'qixi_final_items':[items[i] for i in ['30101449','30101450']],
    'limits':['configured USD fallback, SDK region price has priority; no live checkout price',
        'configuration day is not a verified calendar date or automatic post-payment delivery',
        'box40305047 is a choice box, not two simultaneously granted avatar frames',
        'no never-rerun or only-source exclusivity claim']}
(OUT/'calendar_compare_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
    'checks':['four calendar->day reward->item->gift->USD grade chains',
        'seven-day new cases vs24-day Christmas calendar verified in full',
        'Qixi box actual two choice rows->permanent avatar-frame entities, choose one',
        'purchase/catch-up/closing rules and SKU fallback behavior verified'],
    'limits':proof['limits']}
(OUT/'calendar_compare_validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
