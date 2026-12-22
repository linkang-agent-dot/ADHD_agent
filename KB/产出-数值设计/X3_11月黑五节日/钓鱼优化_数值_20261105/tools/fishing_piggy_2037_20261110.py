"""Proposal only: Voyage source audit, conservative ROI cap and 7-day replay."""
from pathlib import Path
import json,hashlib,subprocess,sys
import numpy as np
from fishing_daily_clone_20261110 import tab
from fishing_basis_inputs_20261109 import inputs
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/存钱罐_大富翁对齐_2037'
REPO=r'C:\x3-project'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 OUT.mkdir(exist_ok=True)
 refs={b:subprocess.check_output(['git','-C',REPO,'rev-parse','origin/'+b]).decode().strip() for b in ['dev','dev_festival','dev_festival_11','qa']}
 rev=refs['dev_festival_11'];source={};hashes={}
 # Known Halloween IDs; content chain is resolved, never inferred from names.
 ao,hashes['ActvOnline__ActvOnline']=tab(rev,'ActvOnline__ActvOnline');source['ao']=[x for x in ao if x['ID'] in ['102811','102812','102813','102814']]
 vo,hashes['ActvVoyage__ActvVoyage']=tab(rev,'ActvVoyage__ActvVoyage');source['voyage']=[x for x in vo if x['ID'] in {y['ContentID'] for y in source['ao']}]
 pk,hashes['Pack__Pack']=tab(rev,'Pack__Pack');pids={v for x in source['voyage'] for k,v in x.items() if 'PiggyBankPackID' in k};source['packs']=[x for x in pk if x['ID'] in pids]
 pr,hashes['Pack__PackPrice']=tab(rev,'Pack__PackPrice');source['prices']=[x for x in pr if x['Id'] in {y['Price'] for y in source['packs']}]
 rw,hashes['Reward__Reward']=tab(rev,'Reward__Reward');source['rewards']=[x for x in rw if x['RewardID'] in {y['Content'] for y in source['packs']}]
 source['compass_anchor_packs']=[x for x in pk if x['ID'] in ['13017','13018','13019','13020']]
 source['compass_anchor_rewards']=[x for x in rw if x['RewardID'] in {y['Content'] for y in source['compass_anchor_packs']}]
 it,hashes['Item__Item']=tab(rev,'Item__Item');source['items']=[x for x in it if x['ID'] in ['1057','2022','9201070']]
 cfg,h=tab('80583a252f8054c89636c6c529ddefee6afad839','ActvFishingGameCfg__ActvFishingGameCfg');source['fishing_cfg']=cfg;hashes['fishing_cfg_80583a2']=h
 for branch in refs:
  assert refs[branch]
 # Candidate IDs are not reservations. Check every table-wide key, across all four snapshots.
 specs=[('Pack__Pack','ID',4903120,3),('Pack__Pack','Group',49120,3),('Reward__Reward','RewardID',82062600,3),('Reward__Reward','ID',41009600,9)]
 ids=[];audits=[]
 for name,col,start,count in specs:
  sets={b:{x[col] for x in tab(rv,name)[0] if col in x} for b,rv in refs.items()}
  while any(str(k) in s for s in sets.values() for k in range(start,start+count)):start+=count
  proposed=list(range(start,start+count));ids.append(dict(table=name,column=col,values=proposed,reserved=False))
  audits.extend(dict(branch=b,commit=refs[b],table=name,column=col,values=proposed,collision=any(str(k) in s for k in proposed)) for b,s in sets.items())
 steady=json.loads((ROOT/'基础收益表_20261109/data/steady.json').read_text(encoding='utf-8'))
 ev={}
 for rod in ['免费竿','×5竿','×10竿','跳过动画竿']:
  key='21760001|'+rod+'|conf|cur'
  if key in steady:
   x=steady[key];ev[rod]=(x['point']+x['hit']+x['comp'])*.048
 assert '免费竿' in ev and '跳过动画竿' in ev
 tiers=[]
 for price,compass,gems,vip,gate in [(19.99,45,10000,50,60),(49.99,113,25000,125,120),(99.99,225,50000,250,180)]:
  bait=round(compass/ev['跳过动画竿'])
  # 2022 is one 100-VIP-point item, valued 200 gems each in reference tool.
  fixed=gems/500+vip*200/500
  tiers.append(dict(price=price,source_compass=compass,gem=gems,vip100_item=vip,gate_bait=gate,bait=bait,source_value=compass+fixed,source_roi=(compass+fixed)/price,roi_by_rod={r:(fixed+bait*v)/price for r,v in ev.items()},coin_ev_by_rod={r:bait*v/.048 for r,v in ev.items()},gross_bait_cost=price/bait))
 # Extend only the offline simulator. All gameplay inputs and raw 50/50 remain frozen.
 old=Path(__file__).with_name('fishing_basis_sim_20261109.py').read_text(encoding='utf-8')
 changes=[('def run_basis(','def run_piggy('),('days=np.zeros((n,7,14))','days=np.zeros((n,7,17))'),('purchased=np.zeros(len(costs),np.int64);seen=', 'progress=0;did_buy=False\n        purchased=np.zeros(len(costs),np.int64);seen='),('for day in range(7):\n            daily_bought=', 'for day in range(7):\n            if did_buy:progress=0\n            did_buy=False\n            daily_bought='),('if k==5 and caught<20:continue','if k==5 and progress<60:continue\n                            if k==22 and progress<120:continue\n                            if k==23 and progress<180:continue'),('purchased[buy]+=1;daily_bought[buy]+=1;cash+=costs[buy]','purchased[buy]+=1;daily_bought[buy]+=1;cash+=costs[buy]\n                    if buy==5 or buy>=22:did_buy=True'),('caught=end\n','caught=end;progress+=batch\n'),('wallets[player,day]=wallet','days[player,day,14]=progress\n            days[player,day,15]=int(did_buy)\n            days[player,day,16]=purchased[5]+purchased[22]+purchased[23]\n            wallets[player,day]=wallet')]
 for a,b in changes:
  assert old.count(a)==1,(a,old.count(a));old=old.replace(a,b,1)
 simpath=Path(__file__).with_name('fishing_piggy_replay_20261110.py');simpath.write_text(old,encoding='utf-8')
 from fishing_piggy_replay_20261110 import run_piggy
 basis,args=inputs();args=list(args)
 for ix,key,extra in [(7,'cents',[4999,9999]),(8,'bait',[tiers[1]['bait'],tiers[2]['bait']]),(9,'assist',[0,0]),(10,'limit',[7,7])]:args[ix]=np.append(args[ix],extra).astype(np.int64)
 args[7][5]=1999;args[8][5]=tiers[0]['bait'];args[10][5]=7
 daily=np.append(np.array([x['daily_limit'] for x in basis['catalog']],np.int64),[1,1]);daily[5]=1
 cohorts={};ledgers={}
 for name,cap,policy,bp in [('free',0,[0,0,1,0,0],-1),('small',1498,[1,1,1,0,0],1),('medium',17496,[4,1,1,0,0],1),('large',49995,[3,1,0,1,1],1)]:
  for allow in [False,True]:
   q=args[10].copy()
   if bp==-1:q[4]=0
   if name=='small':
    q[:]=0;q[[0,4]]=1
   if not allow:q[[5,22,23]]=0
   n=1024
   z=run_piggy(n,20262037,np.array(policy,np.int64),1,*args,budget_cents=cap,purchase_quota=q,bp_mode=bp,pack_coins=np.zeros(24,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array([20,22,24,28],np.int64),graph_coins=np.zeros(4,np.int64),goals=np.zeros(0,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=daily)
   s,days,_,purchases,_,_,_,_=z;key=name+('_with' if allow else '_control');cum=purchases[:,-1,:];maxp=days[:,:,14].max(axis=1)
   cohorts[key]=dict(cap=cap/100,cash=s[:,0].mean()/100,fish=s[:,1].mean(),game_coin=s[:,2].mean(),rounds=s[:,6].mean(),daily_fish=days[:,:,0].mean(axis=0).tolist(),daily_progress=days[:,:,14].mean(axis=0).tolist(),eligible_tiers=sum((maxp>=t).mean() for t in [60,120,180]),reach_probability=[float((maxp>=t).mean()) for t in [60,120,180]],purchases=cum[:,[5,22,23]].mean(axis=0).tolist(),piggy_cash=float((cum[:,[5,22,23]]@np.array([1999,4999,9999])).mean()/100),piggy_bait=float((cum[:,[5,22,23]]@np.array([t['bait'] for t in tiers])).mean()),players=n)
   ledgers[key+'_stats']=s;ledgers[key+'_days']=days;ledgers[key+'_purchases']=purchases
   print(key,round(cohorts[key]['cash'],2),round(cohorts[key]['fish'],2),cohorts[key]['purchases'],flush=True)
 np.savez_compressed(OUT/'存罐逐日重放.npz',**ledgers)
 mem=Path(r'C:\Users\linkang\.claude\projects\C--Users-linkang\memory\reference_x3_voyage_piggybank.md')
 d=dict(status='PROPOSAL_ONLY_NOT_CONFIGURED',coin_usd=.048,source_branch=rev,branches=refs,source=source,source_table_sha256=hashes,reference_valuation={'compass1057_usd':1,'vip100_item2022_usd':.4,'diamond_usd':.002,'tool':r'C:\ADHD_agent\KB\方法论\tools\x3_pack_rate_compare.py','verified_net_price':False,'note':'1057=$1和2022=$.4仅旧工具面值情景；13017~20均混足额钻/VIP，不能当纯售价锚。官方1057价值为空，最终同ROI未放行'},basis_bait_ev_usd=ev,tiers=tiers,cohorts=cohorts,candidate_ids=ids,id_audit=audits,source_regression={'memory':str(mem),'sha256':sha(mem),'result':'7月27用户Editor实测买→切档→跨UTC0清零→重攒→复购；此为历史回归，非本次钓鱼实机'},simulation_scope='7日、1024人/路径、预算逐日1/7释放；逐批钓鱼基础概率和首获返饵、BP不变；原始50/50和已定竿倍率；新罐三档替换旧2.99罐。未叠1%发币、65BP币、39累充、新拼图或每日返5饵',basis_model_sha256=sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json'),emission_model_sha256=sha(ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json'),replay_script_sha256=sha(simpath),configuration_written=False)
 (OUT/'存钱罐模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'tiers':tiers,'candidate_ids':ids,'audits':len(audits)},ensure_ascii=False))
if __name__=='__main__':main()
