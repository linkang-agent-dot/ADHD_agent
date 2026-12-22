# 整期(D1-D5)实领可估价奖励 ROI，口径同首日 realized_roi.py：500钻/$，鱼币/鱼饵/无估价物件不计
import json,collections,sys
from decimal import Decimal as D
root=r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼优化_数值_20261105\sources\per_bait'
v={**json.load(open(root+r'\官方完整道具价值摘录.json',encoding='utf-8')),**json.load(open(root+r'\整活动价值复核.json',encoding='utf-8'))['valuations']}
rows=json.load(open('roi_assets.json',encoding='utf-8'))
out={}
for grp in ('all','top20'):
    spend=D(0);users=0;src=collections.defaultdict(D);unval=collections.Counter()
    for r in rows:
        if grp=='top20' and r['grp']!='top20': continue
        if r['src']=='_spend': spend+=D(r['qty'])/100; users+=r['users']; continue
        aid=r['asset_id'].split('_')[-1]; g=(v.get(aid) or {}).get('gems')
        if g is None or aid in ('9201070','9201071','9201077'): unval[f"{r['src']}:{aid}"]+=r['qty']; continue
        src[r['src']]+=D(str(g))*r['qty']/500
    core=src['atlas']+src['exchange']
    out[grp]=dict(users=users,spend=str(round(spend,2)),atlas_usd=str(round(src['atlas'],2)),exchange_usd=str(round(src['exchange'],2)),dailyrank_usd=str(round(src['dailyrank'],2)),
      core_usd=str(round(core,2)),core_roi=str(round(core/spend,2)),core_plus_rank_roi=str(round((core+src['dailyrank'])/spend,2)),unvalued=dict(unval))
json.dump(out,open('realized_roi_5d.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False,indent=1))
