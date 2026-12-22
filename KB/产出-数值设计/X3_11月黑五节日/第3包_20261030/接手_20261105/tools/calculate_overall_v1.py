"""Whole-activity discussion model. Reads frozen evidence; writes this KB only."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, hashlib, json, math
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT.parent/'老虎机正式数值_20261104'
OUT=ROOT/'整体数值_v1_证据';OUT.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
v1=read(OLD/'计算结果.json');v2=read(OLD/'福箱对齐_v2/老虎机v2计算.json')
GPU=500;UNIT=v2['valuation_unchanged_except_new_explicit_reference_anchors'];EV=v1['main_ev_items_per_spin']
PACKS=v2['paid_packs']
STAGES=[(25,[('COIN',20)]),(125,[('19003',1)]),(250,[('CORE',40)]),
 (500,[('COIN',100),('COUPON',1)]),(1000,[('19003',2),('CORE',120)]),
 (2000,[('5304403',1),('CORE',240)]),(2500,[('CORE',320)]),
 (3000,[('5304405',1),('CORE',400)]),(4000,[('CORE',1680)])]
H_SHOP={'5304411':2100,'5304412':500,'82046':200}
assert sum(H_SHOP.values())==2800
def stage(n):
 c=Counter()
 for gate,rs in STAGES:
  if n>=gate:c.update(dict(rs))
 return dict(c)
assert stage(4000)['CORE']==2800 and stage(4000)['COUPON']==1

rows=list(csv.DictReader((OLD/'_216结果对照.csv').open(encoding='utf-8-sig')))
assert len(rows)==216 and sum(int(r['weight']) for r in rows)==1000000
groups=v1['groups'];assert len(groups)==13
assert abs(sum(g['probability'] for g in groups)-1)<1e-12

# A single bounded seven-day integer procurement DP, including every five-price combination.
max_units=sum(p['S']//25*p['daily_limit']*7 for p in PACKS)
dp=[math.inf]*(max_units+1);dp[0]=0;paths=[None]*(max_units+1);paths[0]=[0]*5
for j,p in enumerate(PACKS):
 for _ in range(p['daily_limit']*7):
  k=p['S']//25
  for i in range(max_units,k-1,-1):
   if dp[i-k]+p['cents']<dp[i]:
    dp[i]=dp[i-k]+p['cents'];paths[i]=paths[i-k].copy();paths[i][j]+=1
def cheapest(target,free=7):
 lo=max(0,math.ceil((target-free)/25));i=min(range(lo,max_units+1),key=lambda i:dp[i])
 return {'target_S':target,'cash_usd':dp[i]/100,'paid_S':i*25,'free_S':free,'counts':paths[i]}
mincost=np.array([cheapest(n)['cash_usd'] for n in range(4001)])

# Exact sequential daily collection: occurrence order and multiplier follow the production rules.
symbols=[4,6,2,1,3,5];targets=[1,3,3,2,2,2];awards=[10,10,15,15,20,30]
states=[tuple(targets[:i]+[p]+[0]*(5-i)) for i in range(6) for p in range(targets[i])]+[tuple(targets)]
index={s:i for i,s in enumerate(states)}
outcomes=[([int(x) for x in r['symbols'].split(',')],int(r['weight'])/1e6) for r in rows]
def transition(s,sy,mult):
 p=list(s)
 for pos,sym in enumerate(sy):
  if sym in sy[:pos]:continue
  for i,(want,t) in enumerate(zip(symbols,targets)):
   if want==sym and (i==0 or p[i-1]>=targets[i-1]) and p[i]<t:p[i]=min(t,p[i]+sy.count(sym)*mult)
 return tuple(p)
matrices={}
for mult in [1,5,10]:
 M=np.zeros((len(states),len(states)))
 for j,s in enumerate(states):
  for sy,p in outcomes:M[j,index[transition(s,sy,mult)]]+=p
 assert np.allclose(M.sum(axis=1),1);matrices[mult]=M
earned=np.array([sum(a for p,t,a in zip(s,targets,awards) if p>=t) for s in states])
def daily(spent,mult):
 dist=np.zeros(len(states));dist[0]=1
 for _ in range(spent//mult):dist=dist@matrices[mult]
 for _ in range(spent%mult):dist=dist@matrices[1]
 return float(dist@earned)
def weekly_daily(n,mult=1):
 a,b=divmod(n,7)
 return (7-b)*daily(a,mult)+b*daily(a+1,mult)
def e_upper(e):return min(e,7200)*6.25+max(0,e-7200)*3.125

SEED=37911105;SAMPLES=50000
# Joint-outcome Monte Carlo stopping time. Cosmetics are not random drops; only H is random.
core_models=[];core_cdfs={}
for mult in [1,5,10]:
 rng=np.random.default_rng(SEED+mult);h=np.zeros(SAMPLES,dtype=np.int32);first=np.zeros(SAMPLES,dtype=np.int16);cdf={0:0.0}
 for spent in range(mult,4001,mult):
  u=rng.random(SAMPLES);h+=(np.where(u<.241995,1,np.where(u<.311995,3,0))*mult).astype(np.int32)
  total=h+stage(spent).get('CORE',0)
  first[(first==0)&(spent>=2000)&(total>=2800)]=spent
  if spent%25==0 or spent in [1007,3007]:cdf[spent]=float((first>0).mean())
 assert np.all(first>0)
 # Concrete 99.99 policy: buy 500S only when balance cannot fund the next spin, max2/day.
 # An exhausted daily quota defers play until next UTC day and grants that day's free1S.
 k=np.arange(1,15);capacity=500*k+np.minimum(7,k//2+1)
 pack_counts=np.searchsorted(capacity,first,side='left')+1
 q=np.quantile(first,[.1,.5,.9,.99]).tolist()
 core_models.append({'multiplier':mult,'samples':SAMPLES,'seed':SEED+mult,
  'mean_first_S':float(first.mean()),'mean_S_standard_error':float(first.std(ddof=1)/math.sqrt(SAMPLES)),'S_p10_p50_p90_p99':q,
  'nominal_mean_usd_at5S_per_usd':float(first.mean()/5),
  'greedy_99_99_policy_expected_cash':float((pack_counts*99.99).mean()),
  'greedy_99_99_policy_p10_p50_p90_cash':np.quantile(pack_counts*99.99,[.1,.5,.9]).tolist(),
  'clairvoyant_minimum_purchase_bound_mean_NOT_policy':float(mincost[first].mean()),
  'full_by_3000':cdf.get(3000),'full_by_3500':cdf.get(3500),'hard_pity_S':4000,
  'earliest_possible_S':2000,'earliest_possible_seven_day_cost':cheapest(2000)['cash_usd']})
 core_cdfs[str(mult)]=cdf

def rank_probability(n,mult=1):
 rng=np.random.default_rng(SEED+n+mult);q,rem=divmod(n,mult)
 probs=[sum(g['probability'] for g in groups if g['same']==same) for same in [1,2,3]]
 draws=rng.multinomial(q,probs,size=SAMPLES);score=(draws@np.array([1,3,5]))*mult
 if rem:score+=rng.multinomial(rem,probs,size=SAMPLES)@np.array([1,3,5])
 return float((score>=3000).mean())

def full_set_probability(n,mult):
 if n<2000:return 0.0
 if n>=4000:return 1.0
 rng=np.random.default_rng(SEED+n+mult+30000);q,rem=divmod(n,mult)
 probs=[1-.241995-.07,.241995,.07]
 h=(rng.multinomial(q,probs,size=SAMPLES)@np.array([0,1,3]))*mult
 if rem:h+=rng.multinomial(rem,probs,size=SAMPLES)@np.array([0,1,3])
 return float((h+stage(n).get('CORE',0)>=2800).mean())

definitions=[('免费','非付费体验',None,0),('小R','一次4.99体验',0,1),('中R','一次49.99目标',3,1),
 ('大R','四次49.99目标',3,4),('超R','六次99.99私密目标',4,6),('顶部追求','八次99.99整套上限',4,8)]
scenarios=[]
for role,label,idx,count in definitions:
 cash=0 if idx is None else PACKS[idx]['cents']*count/100
 paid=0 if idx is None else PACKS[idx]['S']*count;n=paid+7;st=stage(n)
 by_mult={str(m):weekly_daily(n,m) for m in [1,5,10]}
 e=n*EV['COIN']+st.get('COIN',0)+by_mult['1']
 h=n*EV['CORE']+st.get('CORE',0)
 direct=n*sum(EV[i]*UNIT[i] for i in ['19003','4302','52003'])+st.get('19003',0)*UNIT['19003']
 gems=0 if idx is None else PACKS[idx]['gems']*count
 vip=0 if idx is None else PACKS[idx]['vip']*count*UNIT['2022']
 # E fractional relaxation already overvalues residual E/B relative to 1-gem recycling.
 # H recycling adds an upper bound of every earned H; a redeemer actually recycles less.
 mat=direct+e_upper(e)+h
 any_bet=direct+e_upper(n*EV['COIN']+st.get('COIN',0)+700)+h
 scenarios.append({'role':role,'label':label,'is_forecast':False,'pack_index':idx,'pack_count':count,
  'cash_usd':cash,'paid_S':paid,'free_S':7,'spent_S':n,'stages':st,
  'main_expected':{i:n*v for i,v in EV.items()},'daily_E_by_mult':by_mult,
  'E_mean':e,'H_mean_before_cosmetic_spend':h,'direct_gems':gems,'vip_gems':vip,
  'material_plus_cashback_gems_upper':mat+gems,'roi_no_vip_upper':(mat+gems)/(cash*GPU) if cash else None,
  'roi_with_vip_upper':(mat+gems+vip)/(cash*GPU) if cash else None,
  'roi_with_vip_any_bet_upper':(any_bet+gems+vip)/(cash*GPU) if cash else None,
  'rank_qualify_probability_x1_simulated':rank_probability(n),
  'rank_qualify_probability_by_mult':{str(m):rank_probability(n,m) for m in [1,5,10]},
  'full_set_probability_simulated_by_mult':{str(m):full_set_probability(n,m) for m in [1,5,10]},
  'private_skin_probability':int(n>=3000),'legend_skin_probability':int(n>=2000),'full_set_guaranteed':n>=4000,
  'coupons':st.get('COUPON',0),'optional_coupon_pack_usd':19.99 if st.get('COUPON') else 0,
  'coupon_bonus_item':'7002','coupon_bonus_qty_if_redeemed':10 if st.get('COUPON') else 0})

comparison=[]
for old,b in zip(v2['scenarios'],v2['comparison']):
 n=old['consumed_S'];h=n*EV['CORE']+stage(n).get('CORE',0)
 newroi=old['roi_with_vip_any_bet_upper']+h/(old['cash_usd']*GPU)
 assert b['box_lower_minus3se']>newroi
 comparison.append({'cash':old['cash_usd'],'slot_previous_upper':old['roi_with_vip_any_bet_upper'],
   'slot_whole_v1_upper_incl_H_recycle':newroi,'box_lower':b['box_core_complete_valued_lower_roi_incl_vip'],
   'box_lower_minus3se':b['box_lower_minus3se'],'margin':b['box_lower_minus3se']-newroi})

gradient_path=Path('C:/ADHD_agent/KB/产出-数据分析/X3_周年庆_整体回归_20261008/gradient.json')
gradient=read(gradient_path)
history=[{'role':r['rb'],'whole14day_circus_p50':r['p50'],'seven_day_linear_reference_not_forecast':r['p50']/2,'users':r['users']} for r in gradient['circus_pct_by_r'] if r['rb']!='非R']
sources=[OLD/'计算结果.json',OLD/'_216结果对照.csv',OLD/'福箱对齐_v2/老虎机v2计算.json',gradient_path]
result={'status':'WHOLE_VERSION_DISCUSSION_ONLY_NOT_APPROVED_NOT_CONFIGURED','GPU':GPU,'unit':UNIT,'paid_packs':PACKS,
 'stages':STAGES,'H_shop':H_SHOP,'groups':groups,'main_ev':EV,'daily':{'symbols':symbols,'targets':targets,'E_rewards':awards,'states':len(states)},
 'minimum_paths':[cheapest(x) for x in [25,125,250,500,1000,2000,2500,3000,4000]],
 'core_models':core_models,'core_cdfs':core_cdfs,'scenarios':scenarios,'comparison':comparison,
 'rank':{'condition':3000,'expected_score_per_S':v1['score_mean_per_spin'],'nominal_S':3000/v1['score_mean_per_spin'],'top20_tokens':141},
 'history_R_budget_reference':history,'coupon':{'stage':500,'qty':1,'multiplier':2,'pack_id':11600,'price_cents':1999,'bonus_item_id':7002,'base_qty':10,'bonus_qty':10,'eligible':True,'not_assumed_redeemed_in_core_ROI':True},
 'cap':{'max_paid_S':9975,'free_S':7,'max_spent_S':9982,'paid_usd':1994.58,'daily_E_max':700,'stage_E':120,'stage_H':2800,'stage_books':3,'coupon':1,'cosmetics_each_max':1,
  'E_mean_max_daily_upper':9982*EV['COIN']+820,'H_mean_before_spend':9982*EV['CORE']+2800,'main_expected':{i:9982*v for i,v in EV.items()},
  'separate_impossible_simultaneous_item_hard_bounds':{'19003':9982*3+3+20,'4302':9982*2,'52003':9982*2+10+20,'E':9982*160+820,'H':9982*3+2800,'B':9982*2}},
 'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
 'assumptions':['7 daily resets and no initial inventory','Daily scenario evenly allocates consumed S across7days; remainders played x1','No S/E/H/B in coupon eligible bonus','Rank rewards conditional, no current R6 production configuration assumed','H/E/B/S balance recycle at most1gem; ROI H line is an upper bound, not double-counting cosmetics']}
(OUT/'计算结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'core':core_models,'minimums':result['minimum_paths'],'scenarios':[{k:s[k] for k in ['role','cash_usd','spent_S','roi_no_vip_upper','roi_with_vip_any_bet_upper','rank_qualify_probability_x1_simulated']} for s in scenarios],'comparison':comparison},ensure_ascii=False,indent=2))
