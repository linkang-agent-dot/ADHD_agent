"""Bounded ranking-point routes: authoritative fish, proposed two-track BP, selected auto."""
from pathlib import Path
import json,hashlib,itertools
import numpy as np
from fishing_basis_inputs_20261109 import inputs
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/排行榜_P2投放_2047'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 source=Path(__file__).with_name('fishing_bp_replay_20261110.py');s=source.read_text('utf8')
 for a,b in [('def run_bp(','def run_rank('),('daily_limits=None,bp_gates=None):','daily_limits=None,bp_gates=None,horizon=7):'),('for day in range(7):','for day in range(horizon):'),('budget_cents*(day+1)//7','budget_cents*(day+1)//horizon'),('batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 50','batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 1')]:
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
 replay=Path(__file__).with_name('fishing_rank_replay_20261110.py');replay.write_text(s,encoding='utf8')
 from fishing_rank_replay_20261110 import run_rank
 basis,args=inputs();bp=json.loads((ROOT/'收口_20261109/BP_大富翁对齐_2038/BP模型.json').read_text('utf8'));rails=bp['rails'];gates=np.array([x['cumulative_xp'] for x in bp['levels']],np.int64);daily=np.array([x['daily_limit'] for x in basis['catalog']],np.int64)
 def run(n,seed,cap,horizon,mask,policy,pace=0):
  a=list(args);a[7]=a[7].copy();a[7][4]=[0,999,1999,2998][mask]
  a[12]=np.array(rails['FreeReward']['bait_by_level'],np.int64)*(2 if mask&2 else 1)
  a[13]=np.zeros(20,np.int64)
  if mask&1:a[13]+=np.array(rails['AdvanceReward']['bait_by_level'],np.int64)
  if mask&2:a[13]+=np.array(rails['SuperReward']['bait_by_level'],np.int64)
  a[14]=np.zeros(20,np.int64);q=a[10].copy();q[4]=int(mask>0);q[5]=0 # new piggy remains unapproved; never add the obsolete $2.99 piggy
  z=run_rank(n,seed,np.array(policy,np.int64),pace,*a,budget_cents=cap,purchase_quota=q,bp_mode=1 if mask else -1,pack_coins=np.zeros(22,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array([20,22,24,28],np.int64),graph_coins=np.zeros(4,np.int64),goals=np.zeros(0,np.int64),target_mode=0,confirmed_bonus=1,daily_limits=daily,bp_gates=gates,horizon=horizon)
  stats,ds,_,purchases,*_=z;ps=purchases[:,horizon-1,:].mean(axis=0);score=stats[:,21]
  return {'players':n,'mask':mask,'policy':policy,'pace':pace,'cash':float(stats[:,0].mean()/100),'fish':float(stats[:,1].mean()),'ordinary_score':float(score.mean()),'score_se':float(score.std(ddof=1)/np.sqrt(n)),'score_p10':float(np.quantile(score,.1)),'score_p90':float(np.quantile(score,.9)),'score_usd':float(score.mean()*.048),'score_per_actual_usd':None if stats[:,0].mean()==0 else float(score.mean()/(stats[:,0].mean()/100)),'bp_full_probability':float((stats[:,22]>=20).mean()),'purchases':[{'sku':x['sku'],'name':x['name'],'price':([0,9.99,19.99,29.98][mask] if i==4 else x['cents']/100),'mean_count':float(ps[i])} for i,x in enumerate(basis['catalog']) if ps[i]>0],'daily_score':ds[:,:horizon,13].mean(axis=0).tolist(),'free_bait':float(ds[:,:horizon,3:5].sum(axis=(1,2)).mean()),'first_bait':float(stats[:,15].mean())}
 out={};screen=[]
 for name,cap,horizon in [('daily',5000,1),('overall',20000,7)]:
  general=[2,1,1,0,0] if horizon==1 else [4,1,1,0,0]
  out[name]={'cap':cap/100,'horizon_days':horizon,'general':run(1024,20262047,cap,horizon,1,general,0 if horizon==1 else 1),'free':run(1024,20262047,0,horizon,0,[0,0,1,0,0])}
  bymask={}
  for mask in range(4):
   candidates=[]
   for rod,buy,early in itertools.product([0,1,2,3,4],[0,1],[0,1]):
    p=[rod,1,buy,0,early];x=run(64,20265000,cap,horizon,mask,p);candidates.append(x);screen.append({'case':name,**x})
   best=max(candidates,key=lambda x:x['ordinary_score']);bymask[str(mask)]=run(1024,20262047,cap,horizon,mask,best['policy'])
  best=max(bymask.values(),key=lambda x:x['ordinary_score']);out[name]['by_bp_mask']=bymask;out[name]['candidate_optimal']=best
  out[name]['general_threshold']=int(np.ceil(out[name]['general']['ordinary_score']/10)*10);out[name]['optimal_threshold']=int(np.ceil(best['ordinary_score']/10)*10)
  print(name,'general',out[name]['general_threshold'],'optimal',out[name]['optimal_threshold'],'BP',best['mask'],flush=True)
 model={'status':'ROUTE_PROPOSAL_NOT_CONFIGURED','coin_usd':.048,'diamond_per_usd':500,'rank_score':'sum floor(batch_Point*(1+ScoreBonusBp/10000)), excludes target coins, BP coins, shop coins and rank rewards','score_not_currency':True,'daily_requires_new_accumulate_mode':True,'routes':out,'screen':screen,'candidate_policies_per_budget':80,'screen_players':64,'validation_players':1024,'simulation_scope':'Farm21760001 new account, proposed BP 51/89/326 bait with 200XP per fish and Lv20=36000; highest auto single; current fish Point/quality/probability/first refunds from80583a2. All manual catches succeed. All obtained bait consumed. No new piggy/puzzle/daily gift/1% currency. Daily is fresh day1 $50 cap; total seven days $200 cap; later-day carried stock is not priced as zero. Optimal is best among bounded candidates, not exhaustive global optimum. General purchase order is a scenario, not P2 measured sequence.','basis_inputs_sha256':sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json'),'bp_model_sha256':sha(ROOT/'收口_20261109/BP_大富翁对齐_2038/BP模型.json'),'replay_sha256':sha(replay),'configuration_written':False}
 (OUT/'排行榜路径.json').write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
