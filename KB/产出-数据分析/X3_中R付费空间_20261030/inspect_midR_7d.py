import sys,json,collections
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
p=Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_中R付费空间_20261030')
r=json.loads((p/'midR_current7_baskets.json').read_text(encoding='utf-8'))['rows']; d=json.loads((p/'iap_dictionary.json').read_text(encoding='utf-8'))['rows']; meta={x['iap_id']:x for x in d}
active=sum(x['active_users'] for x in json.loads((p/'midR_current7_active.json').read_text(encoding='utf-8'))['rows']); gmv=sum(x['gmv'] for x in r); users={x['user_id'] for x in r};print('TOTAL',json.dumps({'active':active,'payers':len(users),'gmv':round(gmv,2),'orders':sum(x['orders'] for x in r),'payer_rate':len(users)/active,'arppu':gmv/len(users),'duplicate_dim_ids':len(d)-len(meta)},ensure_ascii=False))
prices=collections.defaultdict(list)
for x in r:prices[round(x['price'],2)].append(x)
for price,rs in sorted(prices.items(),key=lambda t:-sum(x['gmv'] for x in t[1]))[:14]:
 print('PRICE',price,round(sum(x['gmv'] for x in rs),2),len({x['user_id'] for x in rs}),sum(x['orders'] for x in rs),round(sum(x['gmv'] for x in rs)/gmv*100,2))
items=collections.defaultdict(list)
for x in r:
 m=meta.get(x['iap_id'],{})
 if m.get('iap_type2')=='通行证BP' or '手册' in m.get('iap_id_name','') or '通行证' in m.get('iap_id_name',''):items[x['iap_id']].append(x)
print('MANUAL_PRODUCTS',len(items))
for i,rs in sorted(items.items(),key=lambda t:-sum(x['gmv'] for x in t[1])):
 m=meta[i];print(json.dumps({'id':i,'name':m['iap_id_name'],'type':m['iap_type'],'format':m['iap_type2'],'scene':m['iap_type3'],'price':sorted({x['price'] for x in rs}),'buyers':len({x['user_id'] for x in rs}),'gmv':round(sum(x['gmv'] for x in rs),2)},ensure_ascii=False))
