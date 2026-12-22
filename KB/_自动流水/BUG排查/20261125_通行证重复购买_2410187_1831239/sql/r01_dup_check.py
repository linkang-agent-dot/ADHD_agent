# 把每笔 BP 订单映射到该用户当时所在期(ods_user_activity 的 activity_start/end)，判同期同档重复；只读本地 json
import json,sys,csv,os
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
TSVDIR='C:/x3-project/gdconfig/tsv'
#TSV=r'C:\x3-project\gdconfig\tsv\ActvBattlePassScore__BattlePassScore.tsv'
bpcols={}
for f,cols in [('ActvBattlePassScore__BattlePassScore.tsv',[4]),('ActvBpFund__ActvBpFund.tsv',[2]),('ActvKVKBP__ActvKVKBP.tsv',[2,3]),('ActvBattlePass__BattlePass.tsv',[7])]:
    R=list(csv.reader(open(os.path.join(TSVDIR,f),encoding='utf-8'),delimiter='\t'))
    for r in R[5:]:
        if not r or not r[0].isdigit(): continue
        packs=[]
        for c in cols:
            if c<len(r): packs+= [p for p in r[c].split('|') if p.strip().isdigit()]
        for i,p in enumerate(packs):
            tier = ('至尊' if len(packs)==1 else ['高级','至尊'][i] if len(packs)==2 and f.startswith('ActvBattlePassScore') else f'档{i+1}')
            bpcols.setdefault(p,[]).append(dict(table=f.split('__')[1][:-4],content=r[0],name=(r[1] or r[2] if len(r)>2 else '')[:40],tier=tier))
CFG={'2260':'107003','2270':'107005','2247':'102247','2253':'106512','2240':'106512','2275':'102269','2278':'102268'}
orders=json.load(open('q01_orders.json',encoding='utf-8'))['rows']
per=json.load(open('q05_cyclic_bp_periods.json',encoding='utf-8'))['rows']+json.load(open('q04_bp_instances.json',encoding='utf-8'))['rows']
deliv=defaultdict(list)
for r in json.load(open('q02_bp_order_delivery.json',encoding='utf-8'))['rows']:
    if r['reason_id']!='bi_usd_charge': deliv[r['order_id']].append(f"{r['asset_id']}x{r['cnt']}")
out=[]
for o in orders:
    if o['iap_id'] not in bpcols: continue
    m=bpcols[o['iap_id']][::-1]  # 多表命中取最后一条(2026016: 2240旧单档→2253三档版的高级档, 现役 106512 用 2253)
    content=m[0]['content']; cfg=CFG.get(content)
    period=None
    if cfg:
        for p in per:
            if p['user_id']==o['user_id'] and p['cfg']==cfg and p.get('activity_start_time',p.get('start_t'))<=o['created_at']<=p.get('activity_end_time',p.get('end_t')):
                period=(p.get('activity_start_time',p.get('start_t'))[:16],p.get('activity_end_time',p.get('end_t'))[:16]); break
    out.append(dict(user_id=o['user_id'],created_at_utc8=o['created_at'][:19],server_id=o['server_id'],order_id=o['order_id'],iap_id=o['iap_id'],pay_price=o['pay_price'],pay_status=o['pay_status'],
        bp_content=content,bp_name=m[0]['name'],tier=m[0]['tier'],actv_cfg=cfg,period=period,delivered=deliv.get(o['order_id'],[])))
key=defaultdict(list)
for x in out: key[(x['user_id'],x['bp_content'],x['tier'],x['period'] or x['order_id'])].append(x['order_id'])
dups={'|'.join(map(str,k)):v for k,v in key.items() if len(v)>1}
json.dump(dict(orders=out,same_period_same_tier_dups=dups,no_delivery=[x['order_id'] for x in out if not x['delivered']]),open('r01_dup_check.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for x in out: print(x['user_id'],x['created_at_utc8'][:16],x['server_id'],x['iap_id'],x['pay_price'],x['bp_content'],x['tier'],x['period'],len(x['delivered']))
print('DUPS',dups); print('NO_DELIVERY',[x['order_id'] for x in out if not x['delivered']])
