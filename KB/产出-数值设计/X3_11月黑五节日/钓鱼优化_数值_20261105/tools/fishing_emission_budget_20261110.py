"""A shared emission-budget candidate, not per-player/SKU overfitting.
Same-cash reference is cloned as a monotone cumulative reward schedule.
Authoritative catch ledgers, rods, first-bait and game score stay unchanged.
"""
from pathlib import Path
import json,hashlib,sys,numpy as np
from fishing_basis_inputs_20261109 import inputs
from fishing_basis_sim_20261109 import run_basis
from fishing_box_reference_20261109 import reference
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'收口_20261109/基础表统一重算_1846';OUT=ROOT/'收口_20261109/统一币价与投放_2020'
def main():
 d=json.loads((BASE/'基础表统一模型.json').read_text(encoding='utf-8'));a=np.load(BASE/'基础表逐批总账.npz');trial=json.loads((OUT/'反推投放候选.json').read_text(encoding='utf-8'));cat=d['basis']['catalog'];n=len(cat);maxcash=17496;bp=100;bp_free=65;paid_game_reserve_per_usd=.7
 # F(c) = one fixed box source's same-budget maximal expected medals.
 # The schedule uses a prefix maximum; cumulative grants never decrease.
 targets=np.zeros(maxcash+1);gift=np.zeros(maxcash+1,np.int64);base_medal=reference(0)['medals'];peak=0
 cached=np.load(OUT/'反推共享预算总账.npz')['reference_medals_by_cash'] if '--reuse-reference' in sys.argv else None
 for c in range(maxcash+1):
  f=cached[c] if cached is not None else reference(c)['medals'];targets[c]=f;peak=max(peak,max(0,int(round(f-base_medal-paid_game_reserve_per_usd*c/100))));gift[c]=peak
  if c%4000==0:print('budget schedule',c,flush=True)
 cases={};ledger={}
 def settle(key,label,s,w,purchases,bpl,kind):
  cash=s[:,0].astype(np.int64);game=(w[:,-1].astype(np.int64)*bp)//10000;lev=bpl[:,-1,0].astype(np.int64);free=3*np.minimum(lev,19)+8*(lev>=20);charge=gift[cash];coin=game+free+charge;ref=np.array([targets[c] for c in cash]);error=coin.mean()/ref.mean()-1
  cases[key]={'label':label,'kind':kind,'cash':float(cash.mean()/100),'fish':float(s[:,1].mean()),'old_coin':float(w[:,-1].mean()),'new_game_coin':float(game.mean()),'free_bp_coin':float(free.mean()),'charge_coin':float(charge.mean()),'new_coin':float(coin.mean()),'reference_medals':float(ref.mean()),'relative_error':float(error),'new_value_usd':float(coin.mean()*.048),'new_value_usd_per_fish':float(coin.mean()*.048/s[:,1].mean()),'purchases':purchases[:,-1].mean(axis=0).tolist(),'bp_bought':bool(np.any(purchases[:,-1,4]))}
  ledger[key+'__coin']=coin;ledger[key+'__game']=game;ledger[key+'__bp']=free;ledger[key+'__charge']=charge;ledger[key+'__cash_cents']=cash;ledger[key+'__raw_coin']=w[:,-1];ledger[key+'__bp_level']=lev
 for k,z in d['cases'].items():
  if k.startswith('current_'):continue
  settle(k,z['label'],a[k+'__stats'],a[k+'__wallet'],a[k+'__purchases'],a[k+'__bp_levels'],'fixed2048')
 basis,args=inputs();plans=[]
 for i,c in enumerate(cat):
  q=np.zeros(n,np.int64);q[i]=1;rod=0;mode=-1
  if i in [0,1,2]:q[:i+1]=1;rod=i+1 if i<2 else 4
  elif i==3:rod=3
  elif i==4:mode=1
  cap=int(q@args[7]);plans.append((f'single_{c["sku"]}',c['name']+'合法单购/竿前置',[rod,0,1,0,1],q,mode,cap))
 for i,p in enumerate(trial['new_portfolio_probes']):plans.append((f'screen_{i}',p['label'],p['policy'],np.array(p['quota'],np.int64),p['bp_mode'],17496))
 for i,(key,label,policy,q,mode,cap) in enumerate(plans):
  s,days,tr,bu,bpl,u,w,e=run_basis(128,20262047,np.array(policy,np.int64),0,*args,budget_cents=cap,purchase_quota=q,bp_mode=mode,pack_coins=np.zeros(n,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array(basis['collection_gates'],np.int64),graph_coins=np.zeros(4,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=np.array([x['daily_limit'] for x in cat],np.int64))
  settle(key,label,s,w,bu,bpl,'heldout128')
  if i%20==0:print('heldout',i,len(plans),flush=True)
 jumps=[{'cash_cents':i,'cumulative_coin':int(gift[i]),'increment_coin':int(gift[i]-gift[i-1])} for i in range(1,len(gift)) if gift[i]>gift[i-1]]
 fixed=[v for v in cases.values() if v['kind']=='fixed2048'];held=[v for v in cases.values() if v['kind']=='heldout128'];best=max(fixed+held,key=lambda x:x['new_coin'])
 result={'status':'BUDGET_REVERSE_PROPOSAL_NOT_CONFIGURED','coin_usd':.048,'coin_gems':24,'basis_path':str(BASE/'基础表统一模型.json'),'basis_sha256':hashlib.sha256((BASE/'基础表统一模型.json').read_bytes()).hexdigest(),'emission_bp':bp,'free_bp_coin':bp_free,'free_bp_by_level':[3]*19+[8],'paid_bp_direct_coin':0,'paid_game_reserve_per_usd':paid_game_reserve_per_usd,'cumulative_schedule_max_cash_cents':maxcash,'cumulative_schedule':jumps,'peer_free_medals':base_medal,'cases':cases,'fixed_path_max_error':max(abs(v['relative_error']) for v in fixed),'heldout_max_error':max(abs(v['relative_error']) for v in held),'best_tested':best,'shop':trial['shop'],'shop_specific':trial['shop_specific'],'historical_dollar_corrections':trial['historical_dollar_corrections'],'rejected_sku_fit':{'file':'反推投放候选.json','reason':'8个固定组合可拟合，但未参加拟合的4.99单补给暴露明显偏差；不用每SKU补币作当前建议'},'scope':'same-cash expected medal alignment in stated full-task/7day scenarios; candidate target tolerance 5%, not yet user approved; pending daily and puzzle excluded','carry_rule':'ordinary and target raw award points share integer 1/10000-coin remainder; apply100bps before inventory grant; directBP/charge coins are not scaled','configuration_written':False,'source_ref':'fishing_box_reference_20261109 reference114838, BP included,629 whitelist,10days; actual same budget, fish7days'}
 np.savez_compressed(OUT/'反推共享预算总账.npz',**ledger,reference_medals_by_cash=targets,cumulative_coins_by_cash=gift);(OUT/'反推共享预算候选.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'fixed_max_error':result['fixed_path_max_error'],'heldout_max_error':result['heldout_max_error'],'jumps':len(jumps),'best':best,'fixed':{k:v for k,v in cases.items() if v['kind']=='fixed2048'}},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
