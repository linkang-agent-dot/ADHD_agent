import json,sys,collections
sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as bf
from q import q
SLOT_EXTRA={**{str(i):"星璃老虎机·连锁" for i in range(3791100,3791114)}, **{str(i):"星璃老虎机·锚点" for i in range(3791121,3791126)}}
MAP={**bf.BF_OVERRIDE, **SLOT_EXTRA}
rows=json.load(open('_cache/orders_W3_老虎机.json',encoding='utf-8'))['rows']
# dup check
ur=collections.defaultdict(set)
for r in rows: ur[r['user_id']].add(r['rb'])
print('users',len(ur),'multi-rb',sum(1 for v in ur.values() if len(v)>1))
un=collections.Counter(); uu=collections.defaultdict(set)
for r in rows:
    if r['iap_id'] not in MAP: un[r['iap_id']]+=r['rev']; uu[r['iap_id']].add(r['user_id'])
ids=[k for k,_ in un.most_common(60)]
names={x['iap_id']:x for x in q('dim_iap_w3_unmapped',"SELECT iap_id, iap_id_name, iap_type2, iap_type3 FROM v1090.dim_iap WHERE iap_id IN (%s)"%",".join("'%s'"%i for i in ids))['rows']}
for k in ids: print(k, round(un[k]), len(uu[k]), names.get(k,{}).get('iap_id_name'), names.get(k,{}).get('iap_type2'))
