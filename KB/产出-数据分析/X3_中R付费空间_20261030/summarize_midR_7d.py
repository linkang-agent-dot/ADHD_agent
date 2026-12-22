from pathlib import Path
from collections import defaultdict
from decimal import Decimal
import datetime, json, statistics, sys

sys.stdout.reconfigure(encoding='utf-8')
OUT=Path(__file__).resolve().parent
def load(name):return json.loads((OUT/(name+'.json')).read_text(encoding='utf-8'))['rows']
rows=load('midR_current7_baskets'); dimensions={r['iap_id']:r for r in load('iap_dictionary')}
active=sum(x['active_users'] for x in load('midR_current7_active'))
users={x['user_id'] for x in rows}; revenue=sum(Decimal(str(x['gmv'])) for x in rows)
overall=load('allR_current7_payers');total_payers=sum(x['buyers'] for x in overall)
mix=len(users)/total_payers
assert next(x['buyers'] for x in overall if x['rb']=='中R')==len(users)
assert Decimal(str(next(x['gmv'] for x in overall if x['rb']=='中R')))==revenue
assert load('midR_current7_level_audit')[0]['rows']==load('midR_current7_level_audit')[0]['users']

prices=[]
for price in sorted({Decimal(str(x['price'])) for x in rows}):
    same=[r for r in rows if Decimal(str(r['price']))==price]
    buyer_count=len({r['user_id'] for r in same});orders=sum(r['orders'] for r in same)
    amount=sum(Decimal(str(r['gmv'])) for r in same)
    products=defaultdict(list)
    for r in same:products[r['iap_id']].append(r)
    details=[{'id':i,'name':dimensions.get(i,{}).get('iap_id_name','未归属'),'gmv':round(sum(x['gmv'] for x in rs),2),'buyers':len({x['user_id'] for x in rs}),'orders':sum(x['orders'] for x in rs)} for i,rs in products.items()]
    prices.append({'price_usd':float(price),'gmv_usd':float(amount),'gmv_share_pct':float(amount/revenue*100),'buyers':buyer_count,'orders':orders,'orders_per_buyer':orders/buyer_count,'buyer_penetration_active_midR_pct':buyer_count/active*100,'buyer_share_paying_midR_pct':buyer_count/len(users)*100,'transacting_skus':len(products),'products':sorted(details,key=lambda x:-x['gmv'])})

manual_raw=load('allR_current7_manuals');manuals=[]
manual_ids=sorted({x['iap_id'] for x in manual_raw})
for sku in manual_ids:
    lines=[x for x in manual_raw if x['iap_id']==sku]
    # Prices are distinct in the grouped source; check one observed price before
    # adding buyers, since summing price-group distinct counts could double-count.
    assert len({x['price'] for x in lines})==1,(sku,'multiple actual prices: request buyer-level de-duplication')
    total=sum(x['buyers'] for x in lines);middle=sum(x['buyers'] for x in lines if x['rb']=='中R')
    meta=dimensions.get(sku,{})
    manuals.append({'id':sku,'name':meta.get('iap_id_name','未归属'),'content':meta.get('iap_type'),'format':meta.get('iap_type2'),'context':meta.get('iap_type3'),'price_usd':lines[0]['price'],'all_R_buyers':total,'mid_R_buyers':middle,'mid_R_gmv_usd':round(sum(x['gmv'] for x in lines if x['rb']=='中R'),2),'mid_R_buyer_mix_pct':middle/total*100,'mix_delta_vs_global_midR_pp':(middle/total-mix)*100,'purchase_penetration_active_midR_pct':middle/active*100,'small_sample':total<30})

growth=[x for x in manuals if x['id'] in ['220003','220004','220005','220006','220007','220008']]
mean_growth_penetration=statistics.mean(x['purchase_penetration_active_midR_pct'] for x in growth)
for x in growth:x['penetration_delta_vs_six_growth_sku_mean_pp']=x['purchase_penetration_active_midR_pct']-mean_growth_penetration
all7_byuser=defaultdict(float)
for r in rows:all7_byuser[r['user_id']]+=r['gmv']
both_prices={price:{x['user_id'] for x in rows if round(x['price'],2)==price} for price in [29.99,49.99]}
summary={
 'generated_at':datetime.datetime.now().astimezone().isoformat(),
 'scope':{'project':'X3 production','window_utc_inclusive_days':['2026-10-23','2026-10-29'],'window_beijing_exclusive_end':['2026-10-23 08:00:00','2026-10-30 08:00:00'],'servers':'all production, not festival-only','R_snapshot':'2026-10-22; official labels first; original historical-report LTV fallback for missing labels','revenue':'successful non-test orders: pay_status=1, actual_charge>0, sum(pay_price), same USD-normalized list-price metric as approved historical report'},
 'mid_R':{'active_users':active,'payers':len(users),'gmv_usd':float(revenue),'orders':sum(x['orders'] for x in rows),'payer_rate_active_pct':len(users)/active*100,'arppu_usd':float(revenue)/len(users),'median_7d_total_spend_usd':statistics.median(all7_byuser.values()),'all_game_payers':total_payers,'mid_R_share_all_payers_pct':mix*100,'both_29_99_and_49_99_buyers':len(both_prices[29.99]&both_prices[49.99])},
 'price_distribution':prices,'growth_manuals':growth,'all_manual_and_bp_skus':sorted(manuals,key=lambda x:-x['mid_R_gmv_usd']),
 'benchmarks':{'buyer_mix':'middle-R buyers / all-R buyers of each SKU; compare to middle-R share of all-game payers','purchase_penetration':'middle-R SKU buyers / 1616 active pre-window middle-R players; this is common-denominator coverage, not eligible/exposed-user conversion','six_growth_sku_mean_penetration_pct':mean_growth_penetration,'overall_midR_payer_rate_pct':len(users)/active*100,'overall_payer_rate_note':'any purchase is a different event from one manual purchase; do not treat their difference as manual conversion lift'},
 'limits':['Observed prices and content supply differ; price shares do not measure causal price elasticity or remaining wallet.','Manual figures are SKU-level; two tiers may be bought in different weeks. Do not infer same-window upgrade conversion from their buyer ratio.','Eligible/exposed audiences have not been recovered. Low-volume and unavailable products must not be read as poor conversion.','Current dictionary labels classify purchases, not a verified list of currently purchasable offers.','SKU purchasers overlap across products; do not sum SKU buyers into unique-player totals.','Small samples below 30 all-R buyers are marked; interpret cautiously.'],
 'source_files':['midR_current7_baskets.json','midR_current7_active.json','midR_current7_level_audit.json','allR_current7_payers.json','allR_current7_manuals.json','iap_dictionary.json'],
 'audit':{'R_snapshot_unique_users':True,'midR_payers_reconcile_allR':True,'midR_gmv_reconcile_allR':True,'dim_iap_unique_ids':len(dimensions)==len(load('iap_dictionary')),'manual_one_price_per_sku':True}
}
(OUT/'中R近7日_价格与手册分析.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

# Render locally: internal payment aggregates remain on disk.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc')
plt.rcParams['font.family']=font.get_name();plt.rcParams['axes.unicode_minus']=False
fig,(ax,bx)=plt.subplots(1,2,figsize=(16,7),gridspec_kw={'width_ratios':[1.12,1]})
fig.patch.set_facecolor('#f6f8fb')
chosen=[4.99,9.99,19.99,29.99,39.99,49.99,99.99]
pp={x['price_usd']:x for x in prices}
remaining=[r for r in rows if round(r['price'],2) not in chosen]
pp[None]={'gmv_share_pct':sum(r['gmv'] for r in remaining)/float(revenue)*100,'buyers':len({r['user_id'] for r in remaining})}
chosen.append(None)
shares=[pp[v]['gmv_share_pct'] for v in chosen]
assert abs(sum(shares)-100)<1e-8
colors=['#bdc9d7']*len(chosen)
for v,c in [(19.99,'#168b7e'),(29.99,'#d79423'),(49.99,'#346bba')]:colors[chosen.index(v)]=c
bars=ax.bar(['其他' if v is None else f'${v:g}' for v in chosen],shares,color=colors,width=.68)
for bar,v,price in zip(bars,shares,chosen):
 ax.text(bar.get_x()+bar.get_width()/2,v+.6,f'{v:.1f}%\n{pp[price]["buyers"]}人',ha='center',fontsize=10)
ax.set_ylim(0,36);ax.set_ylabel('中R总GMV占比（%）');ax.set_title('单笔价格的GMV贡献',loc='left',fontweight='bold',pad=16)
ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
labels=[x['name'].replace('养成手册·','\n') for x in growth]
values=[x['mid_R_buyer_mix_pct'] for x in growth]
bars=bx.barh(labels,values,color=['#346bba' if not x['small_sample'] else '#bdc9d7' for x in growth])
for b,x in zip(bars,growth):
 if x['small_sample']:b.set_hatch('//')
 bx.text(b.get_width()+1,b.get_y()+b.get_height()/2,f'{x["mid_R_buyer_mix_pct"]:.1f}%  ({x["mid_R_buyers"]}/{x["all_R_buyers"]}人)',va='center',fontsize=10)
bx.axvline(mix*100,color='#168b7e',linestyle='--',linewidth=1.8)
bx.text(mix*100+.6,5.7,f'全游戏基准 {mix*100:.1f}%',color='#168b7e',fontsize=10)
bx.set_xlim(0,83);bx.invert_yaxis();bx.set_xlabel('该SKU买家中，中R占比（%）');bx.set_title('养成手册是否集中覆盖中R',loc='left',fontweight='bold',pad=16)
bx.spines[['top','right']].set_visible(False)
fig.suptitle('X3近7日中R付费：价格贡献与养成手册买家构成',x=.06,ha='left',fontsize=20,fontweight='bold')
fig.text(.06,.90,f'2026-10-23—10-29 UTC · 全服全内容 · 活跃中R {active:,}人 / 付费 {len(users):,}人 / GMV ${float(revenue):,.2f}',fontsize=11,color='#455467')
fig.text(.06,.055,'右图斜线：该SKU全R买家不足30人。买家构成 ≠ 活跃中R购买率 ≠ 对可购买人群的转化率。',fontsize=11,color='#455467')
fig.text(.06,.025,'价格贡献受内容供给、开放范围及购买时间影响；不能单独证明价格偏好或剩余付费空间。',fontsize=10,color='#687588')
fig.subplots_adjust(left=.06,right=.98,top=.82,bottom=.18,wspace=.32)
fig.savefig(OUT/'中R近7日_价格与手册分布.png',dpi=160,facecolor=fig.get_facecolor())
print(json.dumps({'summary':summary['mid_R'],'growth_manuals':growth,'output':str(OUT/'中R近7日_价格与手册分析.json')},ensure_ascii=False,indent=2))
