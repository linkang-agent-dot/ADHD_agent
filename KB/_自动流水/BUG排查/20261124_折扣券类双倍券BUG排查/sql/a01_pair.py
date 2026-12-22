# 折扣券机制线上代理体检：1277(黑五省省券→130196~99) / 999998(月卡半价券→30001) 扣券 vs 订单逐条配对
from common import *
import collections
def rd(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))['rows']
cons=rd('q03_coupon_consume_detail');orders=rd('q04_allowance_orders_detail');grants=rd('q05_coupon_grant_detail')
P=lambda s:datetime.datetime.fromisoformat(s)
ITEM2PACK={'Item_1277':{'130196','130197','130198','130199'},'Item_999998':{'30001'}}
DISC={'130196':49.99,'130197':19.99,'130198':9.99,'130199':2.99,'30001':4.99}
ORIG={'130196':99.99,'130197':49.99,'130198':19.99,'130199':4.99,'30001':9.99}
paid=[o for o in orders if o['pay_status']==1]
print('orders total',len(orders),'paid',len(paid),'status',collections.Counter(o['pay_status'] for o in orders))
print('dup order_id',[k for k,v in collections.Counter(o['order_id'] for o in paid).items() if v>1][:10])
used=set();pairs=[];unmatched=[]
for c in cons:
  cand=[o for o in paid if o['iap_id'] in ITEM2PACK[c['asset_id']] and o['server_id']==c['server_id'] and o['user_id']==c['user_id'] and abs((P(o['created_at'])-P(c['created_at'])).total_seconds())<=1 and o['order_id'] not in used]
  if len(cand)>=1:
    o=min(cand,key=lambda o:abs((P(o['created_at'])-P(c['created_at'])).total_seconds()));used.add(o['order_id'])
    pairs.append({'item':c['asset_id'],'order_id':o['order_id'],'iap':o['iap_id'],'pay_price':o['pay_price'],'cur':o['currency_type'],'actual':o['actual_charge'],'dt':(P(o['created_at'])-P(c['created_at'])).total_seconds(),'multi':len(cand)})
  else:unmatched.append(c)
disc_orders=[o for o in paid if o['iap_id'] in DISC and o['iap_id']!='130195' and abs(o['pay_price']-DISC[o['iap_id']])<0.001]
orig_orders=[o for o in paid if o['iap_id'] in ORIG and abs(o['pay_price']-ORIG[o['iap_id']])<0.001]
other=[o for o in paid if o['iap_id'] in DISC and o not in disc_orders and o not in orig_orders]
disc_nocoupon=[o for o in disc_orders if o['order_id'] not in used]
orig_withcoupon=[p for p in pairs if abs(p['pay_price']-ORIG[p['iap']])<0.001]
usd_actual_mismatch=[o for o in paid if o['currency_type'].upper()=='USD' and abs(o['actual_charge']-o['pay_price'])>0.001]
# 原价单下单前券余额（持券却原价）
ev=collections.defaultdict(list)
for a in grants+cons:ev[(a['server_id'],a['user_id'],a['asset_id'])].append(a)
def bal_before(o,item):
  es=[a for a in ev[(o['server_id'],o['user_id'],item)] if P(a['created_at'])<P(o['created_at'])-datetime.timedelta(seconds=1)]
  return max(es,key=lambda a:a['created_at'])['balance'] if es else 0
orig_detail=[]
for o in orig_orders:
  item='Item_999998' if o['iap_id']=='30001' else 'Item_1277'
  if item=='Item_1277' or P(o['created_at'])>=P('2026-11-16 18:34:00'):
    orig_detail.append({'created_at':o['created_at'],'server':o['server_id'],'uid':o['user_id'],'iap':o['iap_id'],'pay':o['pay_price'],'cur':o['currency_type'],'coupon_balance_before':bal_before(o,item)})
by=collections.defaultdict(collections.Counter)
for p in pairs:by[p['item']][(p['iap'],p['pay_price'])]+=1
res={'consume_events':collections.Counter(c['asset_id'] for c in cons),'pairs':len(pairs),'pairs_multi_candidate':sum(p['multi']>1 for p in pairs),
 'pairs_by_item_iap_price':{k:{f'{a}@{b}':n for (a,b),n in v.items()} for k,v in by.items()},
 'unmatched_coupon':unmatched,'discount_price_orders':collections.Counter(o['iap_id'] for o in disc_orders),
 'discount_price_orders_without_coupon':disc_nocoupon,'orig_price_orders_with_coupon':orig_withcoupon,
 'other_price_orders':[{k:o[k] for k in('created_at','server_id','user_id','iap_id','pay_price','currency_type','actual_charge')} for o in other],
 'usd_actual_ne_pay':len(usd_actual_mismatch),
 'orig_price_orders_holding_coupon':[d for d in orig_detail if d['coupon_balance_before']>0],
 'orig_price_orders_count_in_window':len(orig_detail),
 'max_asset_ts':max(c['created_at'] for c in cons+grants),'max_order_ts':max(o['created_at'] for o in orders)}
save('a01_pair_result',res)
for k,v in res.items():
  s=json.dumps(v,ensure_ascii=False,default=str);print(k,':',s[:700])
