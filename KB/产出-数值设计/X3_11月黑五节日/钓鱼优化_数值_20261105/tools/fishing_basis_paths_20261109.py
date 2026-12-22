"""18:46 paths from authoritative basis; no old ad-hoc currency emission fit."""
from pathlib import Path
import json,hashlib
import numpy as np
from fishing_basis_inputs_20261109 import inputs
from fishing_basis_sim_20261109 import run_basis
from fishing_box_reference_20261109 import reference
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/基础表统一重算_1846'
OLD=ROOT/'收口_20261109/同店同币反推_1754/对齐模型.json'
GOALS=np.array([20,25,100,150,300,1000,2550,10000,12550],np.int64)
SCREEN_SEED=20261846;VALIDATION_SEED=20262046;N=2048

def main():
 OUT.mkdir(exist_ok=True)
 basis,args=inputs();cat=basis['catalog'];limit=args[10].copy()
 old=json.loads(OLD.read_text(encoding='utf-8'))
 p={'point_to_coin_bps':10000,'ordinary_batch_floor':True,'target_rewards_multiplied':False,'target_fish_also_point':True,'target_half':basis['half'],'free_bp_total_coin':0,'free_bp_by_level':[0]*20,'collection_gates':basis['collection_gates'],'collection_coin':[0]*4,'pack_coin':cat}
 pc=np.zeros(len(cat),np.int64);fc=np.zeros(20,np.int64)
 gg=np.array(p['collection_gates'],np.int64);gc=np.zeros(4,np.int64)
 daily=np.array([x['daily_limit'] for x in cat],np.int64)
 def sim(n,seed,policy,cap,bpmode,quota=None,trace=False,target_mode=1,confirmed_bonus=1):
  q=limit.copy() if quota is None else np.array(quota,np.int64)
  if bpmode==-1:q[4]=0
  ms=np.full((n,len(GOALS),3),-1.,np.float64)
  s,d,t,buys,bpl,u,w,e=run_basis(n,seed,np.array(policy,np.int64),0,*args,trace_player=0 if trace else -1,budget_cents=int(cap),purchase_quota=q,milestones=ms,bp_mode=bpmode,pack_coins=pc,free_coins=fc,graph_gates=gg,graph_coins=gc,goals=GOALS,target_mode=target_mode,confirmed_bonus=confirmed_bonus,daily_limits=daily)
  calc=s[:,2]+buys[:,-1,:]@pc+np.array([fc[:i].sum() for i in bpl[:,-1,0]])+(u[:,-1,None]>=gg)@gc
  assert np.array_equal(calc,w[:,-1])
  return dict(stats=s,days=d,trace=t,purchases=buys,bp_levels=bpl,unique=u,wallet=w,events=e,milestones=ms,policy=list(policy),cap=int(cap),bp_mode=int(bpmode),quota=q.tolist(),target_mode=target_mode,confirmed_bonus=confirmed_bonus)
 candidates=[]
 policies_source=json.loads((ROOT/'收口_20261109/兑换美元成本/兑换美元成本_模型.json').read_text(encoding='utf-8'))['policies']
 for mode in [-1,1]:
  for i,policy in enumerate(policies_source):
   z=sim(128,SCREEN_SEED,policy,17496,mode)
   candidates.append(z)
  print('screen mode',mode,'done',flush=True)
 # Keep the prior named portfolio in the competition; a greedy purchase order
 # must not erase a known legal, better subset of packages.
 q=np.zeros(len(cat),np.int64);q[[0,1,2,next(i for i,x in enumerate(cat) if x['sku']=='4903081')]]=1
 for mode in [-1,1]:
  qq=q.copy();qq[4]=1 if mode==1 else 0
  for batch in [0,1]:candidates.append(sim(128,SCREEN_SEED,[4,batch,1,0,0],17496,mode,qq))
 # Finite cash/bait/assist weighted knapsack portfolios. The simulation still
 # enforces the achievement gates and rod prerequisites on each portfolio.
 def portfolios_at(budget):
  portfolios={}
  for mode in [-1,1]:
   for rod in range(5):
    base=np.zeros(len(cat),np.int64)
    if rod==3:base[3]=1
    else:base[:(3 if rod==4 else rod)]=1
    if mode==1:base[4]=1
    remain=budget-int(base@args[7])
    if remain<0:continue
    for bw in [.15,.5,1.,2.,4.]:
     for aw in [0.,30.]:
      units=[k for k in range(5,len(cat)) for _ in range(min(int(limit[k]),remain//cat[k]['cents']))]
      dp=np.full(remain+1,-1.e30);dp[0]=0.;chosen=[]
      for k in units:
       c=cat[k]['cents'];v=pc[k]+bw*cat[k]['bait']+aw*cat[k]['assist']
       take=dp[:-c]+v>dp[c:];chosen.append(take.copy());dp[c:]=np.maximum(dp[c:],dp[:-c]+v)
      pos=int(dp.argmax());qq=base.copy()
      for j in range(len(units)-1,-1,-1):
       k=units[j];c=cat[k]['cents']
       if pos>=c and chosen[j][pos-c]:qq[k]+=1;pos-=c
      portfolios[(mode,rod,tuple(qq))]=qq
  return portfolios
 portfolios=portfolios_at(17496)
 for (mode,rod,_),q in portfolios.items():
  for batch in [0,1]:
   for aid in [0,1]:candidates.append(sim(128,SCREEN_SEED,[rod,batch,1,aid,1],17496,mode,q))
 print('portfolios',len(portfolios),'screen total',len(candidates),flush=True)
 wins={mode:max([z for z in candidates if z['bp_mode']==mode],key=lambda z:z['wallet'][:,-1].mean()) for mode in [-1,1]}
 zero=np.zeros(len(cat),np.int64);small=zero.copy();small[[0,14]]=1
 bponly=zero.copy();bponly[4]=1
 smallbp=bponly.copy();smallbp[0]=1
 fixed={
  'current_free':sim(N,VALIDATION_SEED,[0,0,1,0,0],0,-1,zero,True,0,0),
  'current_bp':sim(N,VALIDATION_SEED,[0,0,1,0,0],999,1,bponly,True,0,0),
  'free':sim(N,VALIDATION_SEED,[0,0,1,0,0],0,-1,zero,True),
  'old_small':sim(N,VALIDATION_SEED,[1,1,1,0,0],998,-1,small,True),
  'bp_only':sim(N,VALIDATION_SEED,[0,0,1,0,0],999,1,bponly,True),
  'small_bp':sim(N,VALIDATION_SEED,[1,1,1,0,0],1498,1,smallbp,True),
  'general_no_bp':sim(N,VALIDATION_SEED,[4,1,1,0,0],17496,-1,None,True),
  'general_bp':sim(N,VALIDATION_SEED,[4,1,1,0,0],17496,1,None,True),
 }
 for mode in [-1,1]:
  z=wins[mode];fixed['best_bp' if mode==1 else 'best_no_bp']=sim(N,VALIDATION_SEED,z['policy'],17496,mode,z['quota'],True)
 print('fixed validation complete',flush=True)
 # Goal-directed alternatives: free plus finite budget grid, both BP modes, all rod modes,
 # manual/bulk and either assist use; no clairvoyant choice on validation outcomes.
 budgets=[0,199,299,499,798,998,999,1298,1498,1998,2498,2997,3497,4999,5998,7497,9998,12496,14997,17496,19996,24996,29996,39996]
 pool=list(candidates);generals=[]
 for budget in [19996,24996,29996,39996]:
  for (mode,rod,_),q in portfolios_at(budget).items():
   for batch in [0,1]:
    for aid in [0,1]:pool.append(sim(64,SCREEN_SEED+1,[rod,batch,1,aid,1],budget,mode,q))
 policies=[list(x['policy']) for x in wins.values()]
 policies += [[rod,batch,order,aid,0] for rod in range(5) for batch in [0,1] for order,aid in [(1,0),(2,1)]]
 policies=list(dict.fromkeys(tuple(x) for x in policies))
 for bi,budget in enumerate(budgets):
  for mode in [-1,1]:
   for policy in policies:pool.append(sim(64,SCREEN_SEED+1,policy,budget,mode))
  generals.append(sim(128,SCREEN_SEED+1,[4,1,1,0,0],budget,1 if budget>=999 else -1))
  if bi%6==0:print('goal grid',bi,len(budgets),flush=True)
 def score(z,g):
  hit=z['milestones'][:,g,0]>=0
  return float(np.where(hit,z['milestones'][:,g,0],z['stats'][:,0]).mean())
 goalrows=[];goalraw={}
 for g,goal in enumerate(GOALS):
  row={'goal':int(goal)}
  for label,options in [('optimal',pool),('general',generals)]:
   viable=[z for z in options if np.mean(z['milestones'][:,g,0]>=0)>=.9]
   if not viable:row[label]=None;continue
   z=min(viable,key=lambda z:(score(z,g),z['cap']))
   raw=sim(N,VALIDATION_SEED+1,z['policy'],z['cap'],z['bp_mode'],z['quota'],True)
   hit=raw['milestones'][:,g,0]>=0
   sample_event=next((e for e in raw['events'] if e[11]>=goal),None)
   row[label]={'sample_prefix_counts':None if sample_event is None else sample_event[16:].astype(int).tolist(),'sample_cash':None if sample_event is None else float(sample_event[3]/100),'expected_cash':score(raw,g)/100,'hit_rate':float(hit.mean()),'cash_at_hit_quantiles':np.quantile(raw['milestones'][hit,g,0]/100,[.1,.5,.9]).tolist(),'fish_at_hit':float(raw['milestones'][hit,g,1].mean()),'day_at_hit':float(raw['milestones'][hit,g,2].mean()),'policy':raw['policy'],'cap':raw['cap'],'bp_mode':raw['bp_mode'],'quota':raw['quota'],'purchases':raw['purchases'][:,-1,:].mean(axis=0).tolist()}
   goalraw[f'goal_{goal}_{label}']=raw
  goalrows.append(row)
 print('goal validation complete',flush=True)
 names={'current_free':'现配置参照·免费','current_bp':'现配置参照·BP单买','free':'免费','old_small':'旧小额：低竿＋补给（无BP）','bp_only':'小额：只买BP','small_bp':'小额：BP＋最低竿','general_no_bp':'一般：逐档买（无BP）','general_bp':'一般：BP优先后逐档买','best_no_bp':'候选最优：禁买BP','best_bp':'候选最优：BP优先'}
 cases={};ledger={}
 for key,z in {**fixed,**goalraw}.items():
  for k,v in z.items():
   if isinstance(v,np.ndarray):ledger[key+'__'+k]=v
  if key.startswith('goal_'):continue
  s=z['stats'];w=z['wallet'][:,-1];cash=float(s[:,0].mean()/100);ref=reference(int(round(cash*100)))
  pack=z['purchases'][:,-1,:]@pc;graph=(z['unique'][:,-1,None]>=gg)@gc
  cardcost=np.array([150*min(i,3)+300*max(i-3,0) for i in range(11)])
  card=np.searchsorted(cardcost,w,side='right')-1
  waits=[float(s[:,9+j].sum()/s[:,12+j].sum()) if s[:,12+j].sum() else None for j in range(3)]
  cases[key]={'label':names[key],'cash':cash,'cash_range':(s[:,0][[np.argmin(s[:,0]),np.argmax(s[:,0])]]/100).tolist(),'fish':float(s[:,1].mean()),'rounds':float(s[:,6].mean()),'target_hits':float(s[:,12:15].sum(axis=1).mean()),'actions':float(s[:,7].mean()),'waits':waits,'coin':float(w.mean()),'coin_quantiles':np.quantile(w,[.1,.5,.9]).tolist(),'ordinary':float(s[:,3].mean()),'base':float(s[:,4].mean()),'complete':float(s[:,5].mean()),'pack_coin':float(pack.mean()),'graph_coin':float(graph.mean()),'free_coin':float(np.mean([fc[:i].sum() for i in z['bp_levels'][:,-1,0]])),'coins_per_usd':float(w.mean()/cash) if cash else None,'purchases':z['purchases'][:,-1,:].mean(axis=0).tolist(),'bp_levels_daily':z['bp_levels'].mean(axis=0).tolist(),'daily_coin':z['wallet'].mean(axis=0).tolist(),'daily_fish':np.cumsum(z['days'][:,:,0],axis=1).mean(axis=0).tolist(),'daily_rounds':np.cumsum(z['days'][:,:,10],axis=1).mean(axis=0).tolist(),'daily_cash':np.cumsum(z['days'][:,:,2],axis=1).mean(axis=0).tolist(),'bp_bait_daily':np.array([args[13][:int(i)].sum() for i in z['bp_levels'][0,:,1]]).tolist(),'cards_quantile':np.quantile(card,[.1,.5,.9]).tolist(),'interaction_rate':float((w>=10000).mean()),'interaction_after_cards_rate':float((w-cardcost[card]>=10000).mean()),'reference':ref,'policy':z['policy'],'cap':z['cap'],'quota':z['quota'],'bp_mode':z['bp_mode'],'target_mode':z['target_mode'],'confirmed_bonus':z['confirmed_bonus'],'trace':z['trace'].tolist(),'events':z['events'].tolist()}
 winner=max(['best_no_bp','best_bp'],key=lambda k:cases[k]['coin'])
 # P2 cohort evidence: denominator is activity buyers, not all participants.
 pp=ROOT.parent/'钓鱼鱼竿权益_P2调研_20261105/sku.json'
 a=json.loads(pp.read_text(encoding='utf-8'))['data'];penetration=[]
 for period in ['春节','深海']:
  for r in ['ALL','1超R','2大R','3中R','4小R','5免费']:
   total=next(x for x in a if x['p']==period and x['r']==r and x['tpl']=='ALL')
   bp=next(x for x in a if x['p']==period and x['r']==r and x['tpl']=='2013450075')
   penetration.append({'period':period,'cohort':r,'bp_buyers':bp['buyers'],'activity_buyers':total['buyers'],'participants':total['part'],'penetration':bp['buyers']/total['buyers']})
 out={'shop_base':old['shop_base'],'shop_specific':old['shop_specific'],'finite_depth':old['finite_depth'],'coin_usd':.048,'proposal':p,'version':'20261109_1846_AUTHORITATIVE_BASIS','cases':cases,'winner':winner,'goal_rows':goalrows,'goals':GOALS.tolist(),'p2_bp_penetration':penetration,'p2_source':str(pp),'players_per_case':N,'validation_seed':VALIDATION_SEED,'screen_seed':SCREEN_SEED,'search':{'period_budget_cents':17496,'period_policies':len(policies_source),'portfolio_count':len(portfolios),'period_candidates':len(candidates),'bp_modes':[-1,1],'period_n':128,'goal_n':64,'goal_candidates':len(pool),'goal_policies':len(policies),'goal_budgets':budgets,'goal_screen_min_success':.9,'objective':'period final coins; exchange first-hit cash including failure spending, within enumerated policies/budgets only'},'frozen_model':str(OLD),'frozen_model_sha256':hashlib.sha256(OLD.read_bytes()).hexdigest()}
 out['basis']=basis
 out['alignment']={k:{'reference_coin':z['reference']['medals'],'game_coin':z['coin'],'additional_coin_room':z['reference']['medals']-z['coin'],'can_align_using_only_nonnegative_added_coin':z['reference']['medals']>=z['coin']} for k,z in cases.items() if k not in ['current_free','current_bp']}
 out['status']='REVIEW_ONLY_BASIS_CORRECTED_NO_CONFIG_WRITES'
 half_source=ROOT/'收口_20261109/三目标大奖分配_1718/50_50版.json'
 out['source_sha256']={**basis['basis_sha256'],str(OUT/'基础表输入.json'):hashlib.sha256((OUT/'基础表输入.json').read_bytes()).hexdigest(),str(OLD):out['frozen_model_sha256'],str(pp):hashlib.sha256(pp.read_bytes()).hexdigest(),str(half_source):hashlib.sha256(half_source.read_bytes()).hexdigest()}
 out['implementation_sha256']={str(ROOT/'tools'/name):hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest() for name in ['fishing_basis_inputs_20261109.py','fishing_basis_sim_20261109.py','fishing_basis_paths_20261109.py','render_fishing_basis_20261109.py']}
 np.savez_compressed(OUT/'基础表逐批总账.npz',**ledger)
 (OUT/'基础表统一模型.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'winner':winner,'cases':{k:{f:z[f] for f in ['cash','coin','fish','rounds']} for k,z in cases.items()},'goals':goalrows},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
