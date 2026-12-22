"""Invert common-price emission into an explicit, unconfigured candidate.
Raw fishing ledgers are replayed by exact period-wide carry and static SKU grants;
neither probabilities nor the authoritative current configuration are overwritten.
"""
from pathlib import Path
import json,hashlib,re
import numpy as np
from scipy.optimize import linprog
from fishing_basis_inputs_20261109 import inputs
from fishing_basis_sim_20261109 import run_basis
from fishing_box_reference_20261109 import reference
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020';BASE=ROOT/'收口_20261109/基础表统一重算_1846'
def main():
 OUT.mkdir(parents=True,exist_ok=True);d=json.loads((BASE/'基础表统一模型.json').read_text(encoding='utf-8'));raw=np.load(BASE/'基础表逐批总账.npz');cat=d['basis']['catalog'];n=len(cat);keys=[k for k in d['cases'] if k not in ['current_free','current_bp']]
 free=raw['free__wallet'][:,-1];free_goal=d['cases']['free']['reference']['medals']
 bp=min(range(1,10001),key=lambda b:abs(np.floor(free*b/10000).mean()-free_goal));rate=bp/10000
 paid=keys[1:];a=np.array([d['cases'][k]['purchases'] for k in paid]);game=np.array([np.floor(raw[k+'__wallet'][:,-1]*rate).mean() for k in paid]);target=np.array([d['cases'][k]['reference']['medals'] for k in paid]);cost=np.array([c['cents']/100 for c in cat]);center=42*cost
 # Minimise weighted absolute distance from a smooth 42-coin/$ cash grant.
 # Price is not inferred from the deprecated fishing exchange shop.
 matrix=np.r_[np.c_[np.eye(n),-np.eye(n)],np.c_[-np.eye(n),-np.eye(n)]]
 solution=linprog(np.r_[np.zeros(n),1/cost],A_ub=matrix,b_ub=np.r_[center,-center],A_eq=np.c_[a,np.zeros_like(a)],b_eq=target-game,bounds=[(0,float(c*55)) for c in cost]+[(0,None)]*n,method='highs')
 assert solution.success,solution.message
 grants=np.rint(solution.x[:n]).astype(np.int64);cases={};ledgers={}
 for k in keys:
  z=d['cases'][k];old=raw[k+'__wallet'][:,-1];p=raw[k+'__purchases'][:,-1];g=np.floor(old*rate).astype(np.int64);gift=p@grants;coin=g+gift;goal=z['reference']['medals'];cash=z['cash']
  cases[k]={'label':z['label'],'cash':cash,'peer_cash':z['reference']['cash'],'fish':z['fish'],'old_coin':float(old.mean()),'new_game_coin':float(g.mean()),'new_direct_coin':float(gift.mean()),'new_coin':float(coin.mean()),'target_medal':goal,'relative_error':float(coin.mean()/goal-1),'coin_per_shared_budget_usd':None if not cash else float(coin.mean()/cash),'peer_medal_per_shared_budget_usd':None if not cash else goal/cash,'new_coin_usd':float(coin.mean()*.048),'old_coin_usd':float(old.mean()*.048),'new_usd_per_fish':float(coin.mean()*.048/z['fish']),'purchases':z['purchases'],'reference':z['reference']}
  ledgers[k+'__coin']=coin;ledgers[k+'__game_coin']=g;ledgers[k+'__direct_coin']=gift
 basis,args=inputs();probes=[];seen=set()
 def probe(policy,quota,mode,label):
  token=(tuple(policy),tuple(quota),mode)
  if token in seen:return
  seen.add(token)
  s,days,tr,bu,bpl,u,w,events=run_basis(128,20262046,np.array(policy,np.int64),0,*args,budget_cents=17496,purchase_quota=quota,bp_mode=mode,pack_coins=np.zeros(n,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array(basis['collection_gates'],np.int64),graph_coins=np.zeros(4,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=np.array([x['daily_limit'] for x in cat],np.int64))
  gamecoin=np.floor(w[:,-1]*rate);coin=gamecoin+bu[:,-1]@grants;cash=float(s[:,0].mean()/100);ref=reference(int(round(cash*100)))
  probes.append({'label':label,'policy':policy,'quota':quota.tolist(),'bp_mode':mode,'cash':cash,'coin':float(coin.mean()),'game_coin':float(gamecoin.mean()),'purchases':bu[:,-1].mean(axis=0).tolist(),'reference_medal':ref['medals'],'relative_error':float(coin.mean()/ref['medals']-1)})
 # New direct grants can change the preferred portfolio. Rescreen affordable
 # knapsack portfolios under multiple bait shadow values, all rod/BP modes.
 for mode in [-1,1]:
  for rod in range(5):
   base=np.zeros(n,np.int64)
   if rod==3:base[3]=1
   else:base[:(3 if rod==4 else rod)]=1
   if mode==1:base[4]=1
   remain=17496-int(base@args[7])
   if remain<0:continue
   units=[k for k in range(5,n) for _ in range(min(int(args[10][k]),remain//cat[k]['cents']))]
   for weight in [.15,.5,1.5]:
    dp=np.full(remain+1,-1.e30);dp[0]=0;chosen=[]
    for k in units:
     c=cat[k]['cents'];v=grants[k]+weight*cat[k]['bait'];take=dp[:-c]+v>dp[c:];chosen.append(take.copy());dp[c:]=np.maximum(dp[c:],dp[:-c]+v)
    pos=int(dp.argmax());q=base.copy()
    for j in range(len(units)-1,-1,-1):
     k=units[j];c=cat[k]['cents']
     if pos>=c and chosen[j][pos-c]:q[k]+=1;pos-=c
    for batch in [0,1]:probe([rod,batch,1,0,1],q,mode,f'grant-aware rod{rod}/bp{mode}/bait{weight}/batch{batch}')
  print('new portfolio screen',mode,len(probes),flush=True)
 best=max(probes,key=lambda x:x['coin'])
 historical=ROOT/'收口_20261109/三方对标_1752/历史_1750/正式值_给98_20261109.md';text=historical.read_text(encoding='utf-8');part=text[text.index('## 4. 免费、小额'):];part=part[:part.index('### 总表')];usd=[]
 for line in part.splitlines():
  if line.startswith('| ') and '$' in line and not line.startswith('| 路径'):
   cols=[x.strip() for x in line.strip('|').split('|')]
   if len(cols)==6:
    total=float(cols[2].replace('$',''));unit=float(cols[4].replace('$',''));usd.append({'path':cols[0],'old_total_usd':total,'corrected_same_old_quantity_total_usd':total*.048/.03264,'old_usd_per_fish':unit,'corrected_same_old_quantity_usd_per_fish':unit*.048/.03264})
 vals=json.loads((ROOT/'sources/per_bait/整活动价值复核.json').read_text(encoding='utf-8'))['valuations'];shop=[]
 for z in d['shop_base']:
  v=vals.get(z['item'],{}).get('gems');value=None if not isinstance(v,(int,float)) else v/500*z['quantity'];price=z['price']*.048;shop.append({**z,'goods_usd':value,'cost_usd':price,'roi':None if value is None else value/price})
 result={'status':'EXPLICIT_INVERSE_CANDIDATE_NOT_CONFIGURED','coin_usd':.048,'coin_gems':24,'basis_path':str(BASE/'基础表统一模型.json'),'basis_sha256':hashlib.sha256((BASE/'基础表统一模型.json').read_bytes()).hexdigest(),'emission_bp':bp,'carry_rule':'integer carry in 1/10000 coin across all ordinary/target awards, not per-award truncation; direct SKU coin grants excluded from this multiplier','raw_point_and_growth_unchanged':True,'target_split_before_rounding_unchanged':True,'direct_grants':[{'sku':c['sku'],'name':c['name'],'cents':c['cents'],'old_coin':0,'new_coin':int(x),'coin_per_usd':float(x/(c['cents']/100))} for c,x in zip(cat,grants)],'shop':shop,'shop_specific':d['shop_specific'],'fixed_cases':cases,'new_portfolio_probes':probes,'screen_best':best,'screen_players_per_probe':128,'integer_grant_rounding_max_fixed_error':max(abs(z['relative_error']) for z in cases.values()),'historical_dollar_corrections':usd,'legacy_example_file':str(historical),'max_scope':'eight prespecified portfolios fit; new portfolios screened, not global proof; pending daily and puzzle proposals excluded','configuration_written':False,'source_references':{'peer':'fishing_box_reference_20261109.reference fixed114838, BP included and629 whitelist; 10day box vs7day fishing','valuations':str(ROOT/'sources/per_bait/整活动价值复核.json')}}
 np.savez_compressed(OUT/'反推固定路径总账.npz',**ledgers);(OUT/'反推投放候选.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'emission_bp':bp,'fixed_error':result['integer_grant_rounding_max_fixed_error'],'probe_count':len(probes),'new_best':best},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
