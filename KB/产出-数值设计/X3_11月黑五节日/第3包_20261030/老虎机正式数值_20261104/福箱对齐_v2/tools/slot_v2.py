"""Slot v2: same full7-day valuation ledger as lucky boxes. Only KB outputs."""
from pathlib import Path
from collections import Counter,defaultdict
import json,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OLD=ROOT.parent
v1=json.loads((OLD/'计算结果.json').read_text(encoding='utf-8'))
base=json.loads((ROOT/'福箱完整材料账.json').read_text(encoding='utf-8'))
src=json.loads((ROOT/'source_bundle.json').read_text(encoding='utf-8'))
GPU=500;unit=base['unit'];ev=v1['main_ev_items_per_spin']
PACKS=[{'id':3791101,'price_id':105,'cents':499,'S':25,'gems':2500,'vip':25,'daily_limit':1},
 {'id':3791102,'price_id':107,'cents':999,'S':50,'gems':5000,'vip':50,'daily_limit':1},
 {'id':3791103,'price_id':111,'cents':1999,'S':100,'gems':10000,'vip':100,'daily_limit':1},
 {'id':3791104,'price_id':116,'cents':4999,'S':250,'gems':25000,'vip':250,'daily_limit':1},
 {'id':3791105,'price_id':115,'cents':9999,'S':500,'gems':50000,'vip':500,'daily_limit':2}]
STAGES=[(40,[('COIN',20)]),(125,[('19003',1)]),(250,[('CORE',40)]),
 (500,[('COIN',100)]),(1000,[('19003',2),('CORE',120)]),
 (2000,[('5304405',1),('CORE',240)]),(2500,[('CORE',320)]),
 (3000,[('5304403',1),('CORE',400)]),(4000,[('CORE',480)])]
assert sum(n for _,rs in STAGES for i,n in rs if i=='CORE')==1600
CORE_SHOP={'5304411':1200,'5304412':300,'82046':100}
assert sum(CORE_SHOP.values())==1600

def stage(n):
    c=Counter()
    for gate,rs in STAGES:
        if n>=gate:c.update(dict(rs))
    return dict(c)

# Exact daily Markov process,14 sequential capped states. No independent-axis approximation.
symbols_order=[4,6,2,1,3,5];targets=[1,3,3,2,2,2];awards=[10,10,15,15,20,30]
states=[]
for active in range(6):
    for progress in range(targets[active]):states.append(tuple(targets[:active]+[progress]+[0]*(5-active)))
states.append(tuple(targets));index={s:i for i,s in enumerate(states)}
outcomes=[]
import csv
for r in csv.DictReader((OLD/'_216结果对照.csv').open(encoding='utf-8-sig')):
    outcomes.append(([int(x) for x in r['symbols'].split(',')],int(r['weight'])/1e6))
def transition(state,symbols,mult=1):
    p=list(state)
    for pos,sym in enumerate(symbols):
        if sym in symbols[:pos]:continue
        occ=symbols.count(sym)
        for i,(s,target) in enumerate(zip(symbols_order,targets)):
            if s!=sym or (i>0 and p[i-1]<targets[i-1]) or p[i]>=target:continue
            p[i]=min(target,p[i]+occ*mult)
    return tuple(p)
M=np.zeros((len(states),len(states)))
for j,s in enumerate(states):
    for sy,p in outcomes:M[j,index[transition(s,sy)]]+=p
assert np.allclose(M.sum(axis=1),1)
daily_award=np.array([sum(n for p,t,n in zip(s,targets,awards) if p>=t) for s in states])
def daily(n):
    dist=np.zeros(len(states));dist[0]=1
    dist=dist@np.linalg.matrix_power(M,n)
    return {'requests_x1':n,'ordinary_coin_ev':float(dist@daily_award),'all_finished_probability':float(dist[-1])}

def relaxed_e_value(e):return min(e,7200)*6.25+max(0,e-7200)*3.125
def scenario(pidx,count):
    p=PACKS[pidx];assert count<=p['daily_limit']*7
    cash=p['cents']*count/100;paid=p['S']*count;free=7;n=paid+free;sr=stage(n)
    d,r=divmod(n,7);de=(7-r)*daily(d)['ordinary_coin_ev']+r*daily(d+1)['ordinary_coin_ev']
    e=n*ev['COIN']+sr.get('COIN',0)+de
    direct=n*sum(ev[i]*unit[i] for i in ['19003','4302','52003'])+sum(sr.get(i,0)*unit.get(i,0) for i in ['19003','4302','52003'])
    mat=direct+relaxed_e_value(e)
    worst_daily=direct+relaxed_e_value(n*ev['COIN']+sr.get('COIN',0)+700)
    gems=p['gems']*count;vip=p['vip']*count*unit['2022']
    return {'cash_usd':cash,'paid_S':paid,'free_S':free,'consumed_S':n,'equivalent_x1_spins':n,
      'stage_rewards':sr,'main_expected':{i:n*z for i,z in ev.items()},'daily_E_ev_x1':de,
      'material_value_upper':mat,'gems':gems,'vip_gems':vip,
      'roi_no_vip_upper':(mat+gems)/(cash*GPU),'roi_with_vip_upper':(mat+gems+vip)/(cash*GPU),
      'roi_with_vip_any_bet_upper':(worst_daily+gems+vip)/(cash*GPU),
      'roi_no_vip_any_bet_upper':(worst_daily+gems)/(cash*GPU),
      'e_mean_before_exchange':e,'mean_rank_score':n*2.95985}

scenarios=[scenario(3,1),scenario(3,4),scenario(4,6)]
# Bounded integer minimum-purchase path; same cents as v1 after rescaling S threshold.
def cheapest(target):
    max_units=sum(p['S']//25*p['daily_limit']*7 for p in PACKS)
    dp=[math.inf]*(max_units+1);dp[0]=0;paths=[None]*(max_units+1);paths[0]=[0]*5
    for j,p in enumerate(PACKS):
        for _ in range(p['daily_limit']*7):
            k=p['S']//25
            for i in range(max_units,k-1,-1):
                if dp[i-k]+p['cents']<dp[i]:
                    dp[i]=dp[i-k]+p['cents'];paths[i]=paths[i-k].copy();paths[i][j]+=1
    lo=math.ceil((target-7)/25);i=min(range(lo,max_units+1),key=lambda i:dp[i])
    return {'target_S':target,'cash_usd':dp[i]/100,'paid_S':i*25,'free_S':7,'counts':paths[i]}
paths=[cheapest(t) for t in [2000,3000,4000]]

# Compare to a feasible full core-line lucky-box route within the SAME budget.
# Mean lower bound minus3SE is explicitly statistical, not an absolute confidence guarantee.
comparison=[]
for s in scenarios:
    b=min([c for c in base['cases'] if c['cid']=='1521' and c['route_name']=='prefix' and not c['attached_enabled']],key=lambda c:abs(c['budget_usd']-s['cash_usd']))
    diff=(b['roi_with_vip_lower']-3*b['se_of_roi'])-s['roi_with_vip_any_bet_upper']
    assert diff>0,(s,b,diff)
    comparison.append({'slot_budget_and_spent':s['cash_usd'],'box_budget':b['budget_usd'],'box_actual_spent':b['spent_usd'],
      'box_spins':b['opens'],'box_core_complete_valued_lower_roi_incl_vip':b['roi_with_vip_lower'],
      'box_lower_minus3se':b['roi_with_vip_lower']-3*b['se_of_roi'],
      'slot_upper_roi_any_bet_incl_vip':s['roi_with_vip_any_bet_upper'],'lower_minus_upper_margin':diff,
      'interpretation':'full modeled valued-material pipeline, same available budget; actual spend reported separately; no claim of equality for subjective cosmetics or every purchase route'})

# Optional BP panel uses literal Free+Advance or Free+Super groups, not automatic max level.
T=src['tables'];rwg=defaultdict(list)
for r in T['Reward__Reward.tsv']:rwg[r['RewardID']].append(r)
def reward(rid):
    c=Counter()
    for r in rwg.get(str(rid),[]):
        assert r.get('DropType')=='1';c[r['ItemID']]+=int(r.get('MinNum') or 0)
    return c
bp=[]
for level in [0,5,10,15,20]:
    sums={k:Counter() for k in ['FreeReward','AdvanceReward','SuperReward']}
    for r in T['ActvBattlePassScore__BattlePassScoreReward.tsv']:
        if r.get('Group')=='175' and int(r['Level'])<=level:
            for k in sums:sums[k].update(reward(r[k]))
    bp.append({'achieved_level':level,'required_task_score':level*1500,'free':dict(sums['FreeReward']),
      'advance_increment':dict(sums['AdvanceReward']),'super_increment':dict(sums['SuperReward']),
      'semantics':'Free retained; buying a track grants that track only at achieved levels; not presumed level20; use actual groups, no invented2xFree'})

# Probability of collecting1600H; full set additionally needs3000S baseline skin.
core_models=[]
for mult in [1,10]:
    rng=np.random.default_rng(37911700+mult);ntr=100000;gained=np.zeros(ntr,dtype=np.int32);first=np.zeros(ntr,dtype=np.int32);full=np.zeros(ntr,dtype=np.int32)
    for spent in range(mult,4000+1,mult):
        # three exclusive categories: +1H, +3H or0; same216joint selection reduced exactly.
        roll=rng.random(ntr);gained+=(np.where(roll<.241995,1,np.where(roll<.311995,3,0))*mult).astype(np.int32)
        total=gained+stage(spent).get('CORE',0)
        first[(first==0)&(total>=1600)]=spent
        full[(full==0)&(total>=1600)&(spent>=3000)]=spent
    assert np.all(first) and np.all(full)
    core_models.append({'multiplier':mult,'samples':ntr,'core_first_S_p10_p50_p90_p99':np.quantile(first,[.1,.5,.9,.99]).tolist(),
      'full_first_S_p10_p50_p90_p99':np.quantile(full,[.1,.5,.9,.99]).tolist(),'full_by3000':float((full<=3000).mean()),'deterministic_pity_S':4000})

rank_threshold=3000 # roughly200 draws*$0.2? score formula gives1014S~$203. Lower tiers preserved.
max_paid=sum(p['S']*p['daily_limit']*7 for p in PACKS);max_cash=sum(p['cents']*p['daily_limit']*7 for p in PACKS)/100
result={'status':'RECOMMENDATION_PENDING_INDEPENDENT_REVIEW_AND_USER','GPU':GPU,'paid_packs':PACKS,
 'free_pack':{'id':3791100,'S_per_day':1,'days':7},'cost_num':1,'stages':STAGES,'core_shop':CORE_SHOP,
 'core_main_per_spin':ev['CORE'],'daily':{'symbols':symbols_order,'targets':targets,'E_rewards':awards,'states':len(states),'exact_markov':True},
 'scenarios':scenarios,'cheapest_paths':paths,'comparison':comparison,'optional_BP_2269':bp,'core_probability':core_models,
 'rank_recommendation':{'scope':'single-server','condition':3000,'expected_S_equivalent':3000/2.95985,'expected_nominal_usd':3000/2.95985/5,'reward_slots':'unchanged v1:1/2/3/4-10/11-20;141 tokens total','score_per_result':[1,3,5]},
 'cap':{'max_paid_S':max_paid,'free_S':7,'cash_usd':max_cash,'max_spins':max_paid+7,'stage_CORE_total':1600,
        'main_expected':{i:(max_paid+7)*z for i,z in ev.items()},'daily_E_cap':700,
        'hard_single_item_max_not_simultaneous':{'19003':3*(max_paid+7),'4302':2*(max_paid+7),'52003':2*(max_paid+7),'CORE':3*(max_paid+7),'E_after_all_B80':160*(max_paid+7)}},
 'valuation_unchanged_except_new_explicit_reference_anchors':unit,'not_configured':True,'not_runtime_evidence':True}
(ROOT/'老虎机v2计算.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'scenarios':scenarios,'paths':paths,'comparison':comparison,'core':core_models,'cap':result['cap']},ensure_ascii=False,indent=2))
