import json,sys
from pathlib import Path
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent
def load(n):return json.loads((R/(n+'.json')).read_text(encoding='utf-8'))
s=load('stats_summary'); b=s['bf']; h=s['hw']
print('SUMMARY',json.dumps({k:{a:v for a,v in val.items() if a!='rank_scores'} for k,val in s.items()},ensure_ascii=False))
eligible=sorted([r for r in load('bf_opens') if r['opens']>=2500],key=lambda r:-r['opens'])
paid={r['user_id']:r for r in load('bf_payments')}
def fingerprint(i):
    return 30 if i==1 else 25 if i==2 else 20 if i==3 else 15 if i<=5 else 11 if i<=10 else 7 if i<=20 else 5 if i<=50 else 3
mail=load('rank_settlement'); byuid=defaultdict(list)
for r in mail:
    byuid[r['user_id']].append(r)
verified=[]; mismatches=[]
for i,r in enumerate(eligible,1):
    got=[x['change_count'] for x in byuid[r['user_id']] if x['asset_id']=='Item_11015']
    if got:
        (verified if fingerprint(i) in got else mismatches).append(dict(user_id=r['user_id'],rank=i,got=got))
out=dict(eligible=len(eligible),verified_claimants=len(verified),mismatches=mismatches,unclaimed=len(eligible)-len(verified))
print('SETTLEMENT',json.dumps(out,ensure_ascii=False));(R/'settlement_check.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
if (R/'reach_sample.json').exists() and len(load('reach_sample'))<50000:
    rows=load('reach_sample'); assert len(rows)<50000
    daily=defaultdict(list); users={}; clickers={}
    for r in rows:
        daily[r['day']].append(r);u=r['user_id'];users[u]=True
        if r['clicks']:
            clickers[u]=clickers.get(u,0)+r['clicks']
    out={'visitors':len(users),'clickers':len(clickers),'clicks':sum(clickers.values()),'rate':len(clickers)/len(users) if users else None,'daily':[]}
    for d,rs in sorted(daily.items()):
        n=len(set(r['user_id'] for r in rs));c=len(set(r['user_id'] for r in rs if r['clicks']))
        out['daily'].append(dict(day=d,visitors=n,clickers=c,rate=c/n,clicks=sum(r['clicks'] for r in rs)))
    for name,ids in [('clickers',set(clickers)),('nonclickers',set(users)-set(clickers))]:
        ps=[paid[u] for u in ids if u in paid]
        out[name+'_payment']=dict(payers=len(ps),buyers=sum(r['box_rev']>0 for r in ps),box_rev=sum(r['box_rev'] for r in ps),box_arpc=sum(r['box_rev'] for r in ps)/len(ps) if ps else None)
    ranked=set(r['user_id'] for r in eligible)
    out['qualified_observed']=len(ranked & set(users))
    out['qualified_clicked']=len(ranked & set(clickers))
    print('REACH',json.dumps(out,ensure_ascii=False));(R/'reach_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
