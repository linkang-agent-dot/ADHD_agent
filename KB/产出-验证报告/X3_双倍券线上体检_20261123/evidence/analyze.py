from common import *
import collections,csv,io,re

def read(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
orders=[o for o in read('coupon_orders_detail')['rows'] if o['pay_status']==1 and o['actual_charge']>0];assets=read('coupon_reward_assets')['rows'];coupons=read('coupon_consumption_detail')['rows'];prep=read('prepare_events');scope=read('scope')
raw=list(csv.reader(io.StringIO((ROOT/'source/gdconfig/tsv/Reward__Reward.tsv').read_text(encoding='utf-8-sig')),delimiter='\t'));head=next(r for r in raw if 'RewardID' in r);rewards=[dict(zip(head,r)) for r in raw if r and r[0].isdigit()];smap={s['packID']:s for s in scope};expected={s['packID']:{'Item_'+r['ItemID']:int(r['MinNum']) for r in rewards if r['RewardID']==s['reward']} for s in scope}
print('REWARD_FIELDS',head);print('expected',expected)
# Each player-SKU must be unique in this single activity instance.
key=lambda o:(o['server_id'],o['user_id'],o['iap_id']);og=collections.defaultdict(list);ag=collections.defaultdict(list)
for o in orders:og[key(o)].append(o)
for a in assets:ag[(a['server_id'],a['user_id'],a['reason_sub_id'])].append(a)
duplicate_order_keys=[{'key':k,'orders':v} for k,v in og.items() if len(v)>1];bad=[];verified=[]
for k,oset in og.items():
 got=collections.Counter()
 for a in ag[k]:
  if a['change_type']=='1':got[a['asset_id']]+=a['change_count']
 exp=expected[k[2]];exp={asset:amount*len(oset) for asset,amount in exp.items()}
 item={'server_id':k[0],'user_id':k[1],'sku':k[2],'orders':[o['order_id'] for o in oset],'expected':exp,'received':dict(got),'matches':dict(got)==exp,'asset_count':len(ag[k])}
 (verified if item['matches'] else bad).append(item)
orphans=[{'key':k,'assets':v} for k,v in ag.items() if k not in og];save('reward_reconciliation',{'order_count':len(orders),'unique_order_ids':len({o['order_id'] for o in orders}),'duplicate_player_sku':duplicate_order_keys,'verified':verified,'mismatches':bad,'orphan_asset_groups':orphans})
# Coupon deduction matches nearest order within one second, same server/player.
def dt(t):return datetime.datetime.fromisoformat(t.replace('Z','+00:00'))
pairs=[];unmatched=[]
for c in coupons:
 matches=[o for o in orders if o['server_id']==c['server_id'] and o['user_id']==c['user_id'] and abs((dt(o['created_at'])-dt(c['created_at'])).total_seconds())<=1]
 if len(matches)!=1:unmatched.append({'coupon':c,'orders':matches})
 else:pairs.append({'coupon_event_id':c['event_id'],'order_id':matches[0]['order_id'],'quantity':c['change_count']})
save('coupon_order_reconciliation',{'pairs':pairs,'unmatched':unmatched,'orders_unpaired':[o for o in orders if o['order_id'] not in {p['order_id'] for p in pairs}]})
# Retry cohort: no coupon order in the same calendar day, not proof of failed payment.
gold=read('retry_gold_before_first_corrected')['rows'];retry=read('retry_no_order_candidates');gm={(g['server_id'],g['user_id'],str(g['attempt'])[:10]):g for g in gold};daily=[]
for day in ['2026-11-21','2026-11-22','2026-11-23']:
 os=[o for o in orders if o['created_at'][:10]==day];ps=[p for p in prep if p['day']==day];rs=[r for r in retry if r['day']==day];buckets=collections.Counter();rows=[]
 for r in rs:
  g=gm[(r['server_id'],r['user_id'],day)];balance=g['gold_balance'];bucket='未核' if balance is None else '余额<价格' if balance<r['price_gold'] else '余额>=价格';buckets[bucket]+=1;rows.append({**r,'gold_balance':balance,'gold_at':g['gold_at'],'bucket':bucket})
 daily.append({'day':day,'prepare_count':len(ps),'prepare_users':len({(p['server_id'],p['user_id']) for p in ps}),'orders':len(os),'buyers':len({(o['server_id'],o['user_id']) for o in os}),'amount_usd':round(sum(o['pay_price'] for o in os),2),'token_orders':sum(o['currency_type'].upper()=='TOKEN' for o in os),'cash_orders':sum(o['currency_type'].upper()!='TOKEN' for o in os),'retry_no_order_users':len(rs),'retry_buckets':dict(buckets)})
 if day=='2026-11-21':allretry=[]
 allretry+=rows
save('retry_no_order_with_gold',allretry);save('daily_ground_truth',daily)
print('RECONCILIATION',len(verified),'bad',len(bad),'orphan',len(orphans),'duplicate',len(duplicate_order_keys),'coupon unmatched',len(unmatched));print('DAILY',daily);print('bad_examples',bad[:2])
