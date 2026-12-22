"""Read-only economy extension. Writes KB discussion evidence only; no configuration writes."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,io,json,math,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1]; E=R/'整体数值_讨论稿_证据';E.mkdir(exist_ok=True)
V=json.loads((R/'整体数值_v1_证据/计算结果.json').read_text(encoding='utf-8'))
OLD=R.parent/'老虎机正式数值_20261104'; SRC=R.parent/'_sources'
O=json.loads((OLD/'计算结果.json').read_text(encoding='utf-8'))
WT=Path('D:/X3Worktrees/bf-slot-df-b776-20261105'); sources={}
def read(p):
 raw=p.read_bytes();sources[str(p)]=hashlib.sha256(raw).hexdigest();return raw
def table(name):
 rr=list(csv.reader(io.StringIO(read(WT/'gdconfig/tsv'/name).decode('utf-8-sig')),delimiter='\t'))
 hi=next(i for i,r in enumerate(rr) if r and r[0]=='ID')
 return [dict(zip(rr[hi],r)) for r in rr[hi+1:] if r and r[0].isdigit()]
packs=V['paid_packs'];prob=np.array([g['probability'] for g in V['groups']]);ev=V['main_ev'];unit=V['unit']
def stage(n):
 c=Counter()
 for gate,rewards in V['stages']:
  if n>=gate:c.update(dict(rewards))
 return c
# Recompute historical MEANS from the already frozen full revenue/count buckets.
gp=Path('C:/ADHD_agent/KB/产出-数据分析/X3_周年庆_整体回归_20261008/gradient.json')
grad=json.loads(read(gp));history=[]
for festival,days in [('anniv',31),('circus',14)]:
 sums=defaultdict(lambda:[0,0.])
 for x in grad[festival+'_bucket']:
  sums[x['rb']][0]+=x['n'];sums[x['rb']][1]+=x['rev']
 for role,(users,rev) in sums.items():
  history.append({'festival':festival,'days':days,'role':role,'payers':users,'revenue':rev,'ARPC':rev/users,'ARPC_per_day':rev/users/days,'seven_day_linear_reference':rev/users/days*7})
 overall=grad[festival+'_pct'][0]
 assert sum(x[0] for x in sums.values())==overall['users']
 residual=sum(x[1] for x in sums.values())-overall['rev']
 assert abs(residual)<=1, 'New unexplained source discrepancy exceeds observed one-dollar historical residual'
 history.append({'festival':festival,'days':days,'role':'全付费者','payers':overall['users'],'revenue':overall['rev'],'ARPC':overall['rev']/overall['users'],'ARPC_per_day':overall['rev']/overall['users']/days,'seven_day_linear_reference':overall['rev']/overall['users']/days*7,'bucket_revenue_minus_total_usd':residual})
# Per-S first and second moments, no invented cosmetic value.
hm=ev['CORE'];hvar=.241995+9*.07-hm*hm
moments={}
for key in ['19003','4302','52003','CORE']:
 vals=np.array([dict(g['reward']).get(key,0) for g in V['groups']]);mean=float(prob@vals);var=float(prob@(vals*vals)-mean*mean)
 moments[key]={'mean':mean,'variance':var,'sd':math.sqrt(var),'prob_zero':float(sum(p for p,x in zip(prob,vals) if x==0))}
score=np.array([1 if g['same']==1 else 3 if g['same']==2 else 5 for g in V['groups']]); moments['score']={'mean':float(prob@score),'variance':float(prob@(score*score)-(prob@score)**2)}
for marginal in [6.25,3.125]:
 means=[];within=[]
 for g in V['groups']:
  rewards=dict(g['reward']);b=rewards.get('BOX',0)
  means.append(sum(rewards.get(i,0)*unit[i] for i in ['19003','4302','52003'])+(rewards.get('COIN',0)+28*b)*marginal)
  within.append(b*216*marginal*marginal)
 vals=np.array(means);m=float(prob@vals);between=float(prob@(vals*vals)-m*m);inside=float(prob@np.array(within))
 moments['material_'+str(marginal)]={'mean_gems':m,'row_variance':between,'box_conditional_variance':inside,'one_S_total_variance':between+inside,'nominal_return_over_100gem_per_S':m/100,'note':'E marginal rate only; finite shop, stages, packs, daily and cosmetics are excluded. Independent B openings assumed.'}
# Capacity-aware minimum cost, one through seven remaining daily reset opportunities.
def cost(target,days):
 maxu=sum(p['S']//25*p['daily_limit']*days for p in packs)
 dp=[math.inf]*(maxu+1);dp[0]=0
 for p in packs:
  k=p['S']//25
  for _ in range(days*p['daily_limit']):
   for i in range(maxu,k-1,-1):dp[i]=min(dp[i],dp[i-k]+p['cents'])
 lo=max(0,math.ceil((target-days)/25))
 best=min(dp[lo:],default=math.inf)
 return None if not math.isfinite(best) else best/100
late=[{'days_left':d,'capacity_S':1426*d,'cost_2000':cost(2000,d),'cost_3000':cost(3000,d),'cost_4000':cost(4000,d)} for d in range(1,8)]
# Exact single-player currency/item exposure moments. Box alternatives are separate policies.
exposure=[]
for name,n,cash,gems in [('免费',7,0,0),('小R预算',32,4.99,2500),('中R预算',257,49.99,25000),('大R预算',1007,199.96,100000),('私密预算',3007,599.94,300000),('整套预算',4007,799.92,400000),('满购封顶',9982,1994.58,997500)]:
 s=stage(n);box=n*ev['4302'];books=n*ev['19003']+s['19003'];tokens=n*ev['52003']
 e=n*ev['COIN']+s['COIN']+700
 exposure.append({'scenario':name,'spent_S':n,'cash_usd':cash,'fixed_gems':gems,'expected_books_before_E_shop':books,'expected_tokens_before_E_shop':tokens,'expected_boxes':box,
 'E_mean_with_daily_max_upper':e,'H_mean_before_exchange':n*hm+s['CORE'],
 'book_first_E_shop_books_upper':min(20,e/80),'token_E_shop_qty_upper':min(10,e/160),
 'all_box_to_speed_hours_mean':4*box,'all_box_to_speed_gems_mean':4*box*unit['11004'],
 'all_box_to_wood_mean':20*box,'all_box_to_wood_gems_mean':20*box*unit['55100'],
 'all_box_to_metal_mean':10*box,'all_box_to_metal_gems_mean':10*box*unit['55101'],
 'all_box_to_token_mean':box,'all_box_to_books_mean':box,
 'separate_worst_case_books':3*n+s['19003']+20,'separate_worst_case_tokens_incl_rank':2*n+10+20,
 'recycle_all_EH_upper_mean':e+n*hm+s['CORE'],'max_unopened_B_recycle':2*n,
 'coupon_wine_bonus_max':int(n>=500)*10})
# Budget depth, H lower tail, stage cliff and true cash quantiles of a declared strategy.
depth=[]; rng=np.random.default_rng(379111051);N=100000
for k in range(1,9):
 n=500*k+7;s=stage(n);by={}
 for m in [1,5,10]:
  q,rem=divmod(n,m);h=(rng.multinomial(q,[.688005,.241995,.07],size=N)@np.array([0,1,3]))*m
  if rem:h+=rng.multinomial(rem,[.688005,.241995,.07],size=N)@np.array([0,1,3])
  h+=s['CORE']; by[str(m)]={'H_p10_p50_p90':np.quantile(h,[.1,.5,.9]).tolist(),'full_set_probability':float(((h>=2800)&(n>=2000)).mean())}
 depth.append({'cash':round(k*99.99,2),'S':n,'stage':max([x for x,_ in V['stages'] if x<=n],default=0),'H_mean':n*hm+s['CORE'],'private_fixed':n>=3000,'base_fixed':n>=2000,'by_multiplier':by})
# Same-quality skin hypotheses: only current baseline is simulated, alternatives are not approved.
alternatives=[{'target':'私密固定','S':s,'nominal_usd':s/5,'seven_day_min':cost(s,7)} for s in [2000,2500,3000,3500,4000]]
# Strictly before 3000 differs from including the +400H award at 3000.
strict=[]
for m in [1,5,10]:
 spent=(2999//m)*m;count=spent//m;dist=np.array([1.],dtype=np.longdouble)
 for _ in range(count):
  nd=np.zeros(len(dist)+3,dtype=np.longdouble)
  nd[:-3]+=dist*np.longdouble('.688005');nd[1:-2]+=dist*np.longdouble('.241995');nd[3:]+=dist*np.longdouble('.07');dist=nd
 need=math.ceil((2800-stage(spent)['CORE'])/m)
 strict.append({'multiplier':m,'last_pre3000_S':spent,'stage_H':stage(spent)['CORE'],'H_unit_threshold':need,'probability_full_strictly_before_3000':float(dist[need:].sum()),'pmf_sum':float(dist.sum())})
# Latest 3735 approved contents are frozen at c5bb, not the old ROI table.
special_ref='c5bb0e4ea48';special_tables={}
for file in ['Pack__Pack.tsv','Reward__Reward.tsv']:
 raw=subprocess.check_output(['git','-C','C:/x3-project','show',special_ref+':gdconfig/tsv/'+file])
 sources['git:C:/x3-project@'+special_ref+':gdconfig/tsv/'+file]=hashlib.sha256(raw).hexdigest()
 rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));hi=next(i for i,x in enumerate(rr) if x and x[0]=='ID')
 special_tables[file]=[dict(zip(rr[hi],x)) for x in rr[hi+1:] if x and x[0].isdigit()]
special=[]
for row in special_tables['Pack__Pack.tsv']:
 if row['ID'] in [str(3735000+i) for i in range(1,10)]:
  items=Counter()
  for x in special_tables['Reward__Reward.tsv']:
   if x['RewardID']==row['Content']:items[x['ItemID']]+=int(x['MinNum'])
  usd=[19.99,49.99,99.99][(int(row['ID'])-3735001)%3]
  known=sum(n*unit[i] for i,n in items.items() if i in unit)
  special.append({'pack':row['ID'],'price_id':row['Price'],'usd':usd,'items':dict(items),'known_gems':known,'unpriced_items':[i for i in items if i not in unit],'known_roi_incl_vip':known/(usd*500),'known_roi_excl_vip':(known-items.get('2022',0)*unit['2022'])/(usd*500)})
assert len(special)==9
special_total=Counter()
for x in special:special_total.update(x['items'])
assert special_total['52003']==476 and special_total['19003']==102
slot99_n=507;slot99_st=stage(slot99_n)
slot99_e=slot99_n*ev['COIN']+slot99_st['COIN']+700
slot99_evalue=min(slot99_e,7200)*6.25+max(slot99_e-7200,0)*3.125
slot99_value=150000+slot99_n*sum(ev[i]*unit[i] for i in ['19003','4302','52003'])+slot99_st['19003']*500+slot99_evalue+slot99_n*hm+slot99_st['CORE']
slot99={'S':507,'cash':99.99,'roi_any_bet_upper_incl_vip':slot99_value/(99.99*500),'direct_books_incl_stage':507*.054+1,'direct_tokens':507*.026995,'boxes':507*.038995}
# Read exact current four-period structure and resolve key row references without mutations.
voyage=table('ActvVoyage__ActvVoyage.tsv');reward=table('Reward__Reward.tsv');other=table('ActvVoyage__ActvVoyageOtherReward.tsv')
rw=defaultdict(list)
for x in reward:rw[x['RewardID']].append(x)
voyages=[]
for x in voyage:
 if x['ID'] in ['2815','2816','2817','2818']:
  keep={k:v for k,v in x.items() if v and k not in ['Name','Desc']}
  voyages.append(keep)
# Flow audit of global common materials (count unique reward groups, not total units ever delivered).
flow={}
for item in ['19003','4302','52003','55100','55101','11004','7002']:
 rr=[x for x in reward if x.get('ItemID')==item]
 flow[item]={'reward_rows':len(rr),'unique_reward_groups':len({x['RewardID'] for x in rr}),'not_historical_delivery_volume':True}
for p in [R/'整体数值_v1_证据/计算结果.json',OLD/'_216结果对照.csv',SRC/'p2_slot_config_manifest.json',SRC/'p2_slot_config_2188_rows_20261029T170523Z.json',SRC/'p2_slot_config_2121_components_20261029T170208Z.json']:
 read(p)
out={'status':'DISCUSSION_ONLY_NOT_APPROVED','base_v1':V,'moments':moments,'history_ARPC':history,'late_entry':late,'exposure':exposure,'budget_depth':depth,'private_threshold_options':alternatives,'strict_pre_private':strict,'slot99_comparison':slot99,'special3735':{'ref':special_ref,'packs':special,'totals':dict(special_total),'max_cash_usd':round(sum(x['usd'] for x in special),2)},'voyage_current_rows':voyages,'flow_audit':flow,'samples':N,'seed':379111051,'source_sha256':sources,
 'assumptions':['R role budgets are scenarios, historical ARPC is full festival payer average; not slot forecast','H fixed-budget distribution uses request-multiplied joint result and x1 remainder','Exposure E uses daily700 hard upper and is not actual mean of every scenario','Box allocation policies are mutually exclusive; do not add resource/speed/token lines','No global participation, incremental conversion, progression balance or stage3 ARPC observations supplied']}
(E/'计算扩展.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'moments':moments,'history_ARPC':history,'late_entry':late,'voyage_current_rows':voyages,'flow_audit':flow,'exposure_max':exposure[-1]},ensure_ascii=False,indent=2))
