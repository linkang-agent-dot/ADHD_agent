import json,sys,csv,io
from pathlib import Path
from statistics import median
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent
def load(n): return json.loads((R/(n+'.json')).read_text(encoding='utf-8'))
out={}
for label,n in [('bf',93),('hw',102)]:
    payments=load(label+'_payments'); opens=load(label+'_opens'); paid={r['user_id']:r for r in payments}
    buyers=[r for r in payments if r['box_rev']>0]
    eligible=sorted([r for r in opens if r['opens']>=2500],key=lambda x:-x['opens'])
    rev=sum(r['box_rev'] for r in buyers)
    d=dict(payers=len(payments),buyers=len(buyers),revenue=rev,rev_per_server=rev/n,arpc=rev/len(payments),arppu=rev/len(buyers),penetration=len(buyers)/len(payments),openers=len(opens),qualified=len(eligible),rank_revenue=sum(paid.get(r['user_id'],{}).get('box_rev',0) for r in eligible),rank_game_rev=sum(paid.get(r['user_id'],{}).get('game_rev',0) for r in eligible),qualified_servers=len(set(r['sid'] for r in eligible)),opens4000=sum(r['opens']>=4000 for r in opens))
    d['rank_arppu']=d['rank_revenue']/len(eligible) if eligible else 0
    d['rank_share']=d['rank_revenue']/rev
    d['spend_bands']=[dict(atleast=t,n=sum(r['box_rev']>=t for r in buyers),rev=sum(r['box_rev'] for r in buyers if r['box_rev']>=t)) for t in [400,800,1500]]
    d['rank_top20_rev']=sum(paid.get(r['user_id'],{}).get('box_rev',0) for r in eligible[:20])
    d['rank_scores']=[dict(rank=i+1,opens=r['opens'],box_rev=paid.get(r['user_id'],{}).get('box_rev',0)) for i,r in enumerate(eligible)]
    out[label]=d
print(json.dumps(out,ensure_ascii=False,indent=2))
(R/'stats_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
rows=list(csv.reader(io.StringIO((R/'Reward__Reward.tsv').read_text(encoding='utf-8')),delimiter='\t'))
print('RANK REWARDS',[r for r in rows if len(r)>1 and r[1] in {str(x) for x in range(67021,67039)}])
