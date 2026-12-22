"""Read-only local QA coupon protocol, receipt and asset evidence; omit device IDs."""
import collections
import datetime
import json
from pathlib import Path
import re

out=Path(r'D:\X3RuntimeEvidence\bf_business_20261030')
case=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\bf_coupon_local_20261030_121641')
result=json.loads((case/'result.json').read_text(encoding='utf-8'))
assert result['status'].startswith('LOCAL_COUPON_')
source=Path(r'D:\X3RuntimeEvidence\bf_full_restart_20261030T031000Z\final_ready_v2\bootstrap-game-3080-20261030T031545014860Z.log')
events=[]
for line in source.open(encoding='utf-8',errors='replace'):
    if not '2026-10-30 12:16:40'<=line[:19]<'2026-10-30 12:17:10':continue
    match=re.search(r'->(\w+):(\{.*\})',line)
    if match and match[1] in {'PrepareGiftCouponReq','PrepareGiftCouponAck','CancelGiftCouponReq','CancelGiftCouponAck','BuyGiftReq','BuyGiftAck'}:
        events.append({'time':line[:23],'type':match[1],'data':json.loads(match[2])})
    elif 'GiftCoupon settled player=30978 ' in line or 'GiftCoupon duplicate ignored player=30978 ' in line:
        events.append({'time':line[:23],'type':'settlement','line':line.split(' GiftCoupon ',1)[1].strip()})
assert any(e['type']=='CancelGiftCouponAck' and e['data']['errCode']==10 and not e['data']['cancelled'] for e in events)
assert any(e['type']=='CancelGiftCouponAck' and e['data']['errCode']==0 and e['data']['cancelled'] for e in events)
assert sum(e['type']=='settlement' and e['line'].startswith('settled') for e in events)==1
assert sum(e['type']=='settlement' and e['line'].startswith('duplicate ignored') for e in events)==1
bi=Path(r'C:\x3-project\server\GameServer\bin\Debug\net8.0\logs\game-3080.bi.log')
assets=[]
for line in bi.open(encoding='utf-8',errors='replace'):
    if '\tuser_asset\t' not in line:continue
    f=line.split('\t',4)[4].split('|')
    if len(f)<21 or f[4]!='30978' or not '2026-10-30 04:16:50'<=f[1]<'2026-10-30 04:16:53':continue
    assets.append({'time_utc':f[1],'event_id':f[3],'uid':int(f[4]),'reason':f[11],
                   'pack':f[12],'asset':f[16],'op':int(f[18]),'num':int(f[19]),'balance':f[20]})
credits=collections.Counter()
debits=collections.Counter()
for a in assets:(credits if a['op']==1 else debits)[a['asset']]+=a['num']
assert {k:credits[k] for k in ['Item_52003','Item_1008','Item_1002','Item_2022']}=={
    'Item_52003':94,'Item_1008':120000,'Item_1002':50000,'Item_2022':500}
assert debits['Item_1244']==1 and debits['Item_1700']==9999
assert debits['Item_2022']==500  # The original VIP item auto-uses once.
summary={'status':'COUPON_LOCAL_PROTOCOL_ASSET_AND_DURABLE_RECEIPT_PASS',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sid':3080,'uid':30978,
 'qa_only':True,'source_case':str(case),'protocol_events':events,'assets':assets,
 'credit_totals':dict(credits),'debit_totals':dict(debits),
 'prepared_receipt':result['prepared'],'cancelled_receipt':result['cancelled'],
 'settled_receipt':result['settled'],'before':result['before'],'after':result['after_duplicate'],
 'not_covered':['real-money SDK/channel callback','paid late delivery','refund','cold restart replay'],
 'privacy':'BI fields limited to test user, event, reason and assets; device/UDID omitted.'}
(out/'coupon_protocol_asset_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:summary[k] for k in ['status','credit_totals','debit_totals']},ensure_ascii=False))
