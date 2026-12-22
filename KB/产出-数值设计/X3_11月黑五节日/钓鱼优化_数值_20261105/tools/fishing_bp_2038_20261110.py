"""Read-only Voyage BP clone proposal and explicit BP/no-BP route comparison."""
from pathlib import Path
import json,subprocess,hashlib,collections
import numpy as np
from fishing_daily_clone_20261110 import tab
from fishing_basis_inputs_20261109 import inputs
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/BP_大富翁对齐_2038';REPO=r'C:\x3-project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 OUT.mkdir(exist_ok=True);refs={b:subprocess.check_output(['git','-C',REPO,'rev-parse','origin/'+b]).decode().strip() for b in ['dev','dev_festival','dev_festival_11','qa']};rev=refs['dev_festival_11'];cache={};hashes={}
 def rows(name):
  if name not in cache:cache[name],hashes[name]=tab(rev,name)
  return cache[name]
 ao=[x for x in rows('ActvOnline__ActvOnline') if x['ID'] in ['102268']]
 bp=[x for x in rows('ActvBattlePassScore__BattlePassScore') if x['ID'] in {y['ContentID'] for y in ao}]
 all_levels=[x for x in rows('ActvBattlePassScore__BattlePassScoreReward') if x['Group'] in {y['RewardGroup'] for y in bp}]
 levels=sorted([x for x in all_levels if x['Group']=='176'],key=lambda x:int(x['Level']))
 groups={x[k] for x in levels for k in ['FreeReward','AdvanceReward','SuperReward']};rw=[x for x in rows('Reward__Reward') if x['RewardID'] in groups]
 rr=collections.defaultdict(collections.Counter)
 for x in rw:rr[x['RewardID']][x['ItemID']]+=int(x['MinNum'])
 names={x['ID']:x.get('Name',x['ID']) for x in rows('Item__Item')}
 pid={v for x in bp for v in x['Pack'].split('|')};packs=[x for x in rows('Pack__Pack') if x['ID'] in pid];prices=[x for x in rows('Pack__PackPrice') if x['Id'] in {y['Price'] for y in packs}]
 tasks=[x for x in rows('ActvScore__ActvScoreTask') if x['ID'] in set(bp[-1]['TaskID'].split('|'))]
 valuation=json.loads((ROOT/'sources/per_bait/官方完整道具价值摘录.json').read_text(encoding='utf-8'));steady=json.loads((ROOT/'基础收益表_20261109/data/steady.json').read_text(encoding='utf-8'));ev={}
 for rod in ['免费竿','×5竿','×10竿','跳过动画竿']:
  v=steady['21760001|'+rod+'|conf|cur'];ev[rod]=sum(v[k] for k in ['point','hit','comp'])*.048
 rails={};lvl=[];threshold=0
 for row in levels:
  row=dict(row);row['cumulative_xp']=threshold;row['fish_required']=(threshold+199)//200;threshold+=int(row['Count']);lvl.append(row)
 for track in ['FreeReward','AdvanceReward','SuperReward']:
  total=collections.Counter();bait=[];source=[];dest=[];prior=0
  for x in lvl:
   reward=dict(rr[x[track]]);total.update(reward);source.append(reward);compass=total.get('1057',0);cum=round(compass/ev['跳过动画竿']);bait.append(cum-prior);prior=cum
   r={k:v for k,v in reward.items() if k!='1057'}
   if bait[-1]:r['9201070']=bait[-1]
   dest.append(r)
  known=0;unknown=[]
  for item,count in total.items():
   value=valuation.get(item,{}).get('gems')
   if item!='1057' and isinstance(value,(int,float)):known+=value*count/500
   elif item!='1057':unknown.append(item)
  rails[track]=dict(source_by_level=source,fishing_by_level=dest,source_total=dict(total),bait_by_level=bait,bait_total=sum(bait),known_noncompass_usd=known,unknown_items=unknown)
 # Free doubles only when Super is active when each free reward is received.
 def scenario(mask):
  f=rails['FreeReward'];a=rails['AdvanceReward'];s=rails['SuperReward'];n=(a['source_total'].get('1057',0) if mask&1 else 0)+(s['source_total'].get('1057',0)+f['source_total'].get('1057',0) if mask&2 else 0)
  other=(a['known_noncompass_usd'] if mask&1 else 0)+(s['known_noncompass_usd']+f['known_noncompass_usd'] if mask&2 else 0)
  paid=([0,999,1999,2998][mask])/100
  bait=(a['bait_total'] if mask&1 else 0)+(s['bait_total']+f['bait_total'] if mask&2 else 0)
  return dict(mask=mask,price=paid,source_compass_increment=n,source_known_other_increment=other,source_roi_at_V1_lower_bound=None if not mask else (other+n)/paid,fishing_roi_by_rod_lower_bound={r:(other+bait*v)/paid for r,v in ev.items()} if mask else {},bait_increment=bait,unknown_items=s['unknown_items'] if mask&2 else [])
 schemes=[scenario(i) for i in range(4)]
 # Offline derivative, no repository writes. Gate array represents source ACCUMULATE (Lv1 at zero).
 original=Path(__file__).with_name('fishing_basis_sim_20261109.py').read_text(encoding='utf-8')
 changes=[('def run_basis(','def run_bp('),('daily_limits=None):','daily_limits=None,bp_gates=None):'),('lev=min(20,xp//100)','lev=0\n                for gate in bp_gates:\n                    if caught*200>=gate:lev+=1')]
 for a,b in changes:assert original.count(a)==1,(a,original.count(a));original=original.replace(a,b,1)
 simpath=Path(__file__).with_name('fishing_bp_replay_20261110.py');simpath.write_text(original,encoding='utf-8')
 from fishing_bp_replay_20261110 import run_bp
 basis,baseargs=inputs();daily=np.array([x['daily_limit'] for x in basis['catalog']],np.int64);gates=np.array([x['cumulative_xp'] for x in lvl],np.int64)
 def sim(n,seed,policy,cap,mask,quota=None):
  args=list(baseargs);args[7]=args[7].copy();args[7][4]=[0,999,1999,2998][mask];args[12]=np.array(rails['FreeReward']['bait_by_level'],np.int64)*(2 if mask&2 else 1);args[13]=np.zeros(20,np.int64)
  if mask&1:args[13]+=np.array(rails['AdvanceReward']['bait_by_level'],np.int64)
  if mask&2:args[13]+=np.array(rails['SuperReward']['bait_by_level'],np.int64)
  args[14]=np.zeros(20,np.int64);q=args[10].copy() if quota is None else quota.copy();q[4]=int(mask>0)
  z=run_bp(n,seed,np.array(policy,np.int64),0,*args,budget_cents=cap,purchase_quota=q,bp_mode=1 if mask else -1,pack_coins=np.zeros(22,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array([20,22,24,28],np.int64),graph_coins=np.zeros(4,np.int64),goals=np.zeros(0,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=daily,bp_gates=gates)
  return z
 cases={};logs={}
 def retain(key,z,cap,mask,policy):
  s,dy,_,pu,bpl,_,_,_=z;lev=bpl[:,-1,0];cases[key]=dict(mask=mask,cap=cap/100,policy=policy,players=len(s),cash=s[:,0].mean()/100,fish=s[:,1].mean(),coin=s[:,2].mean(),rounds=s[:,6].mean(),level=float(lev.mean()),full_rate=float((lev==20).mean()),level_histogram=np.bincount(lev,minlength=21).tolist(),daily_level=bpl[:,:,0].mean(axis=0).tolist(),daily_fish=dy[:,:,0].mean(axis=0).tolist(),bp_paid_bait=float(sum(np.array(rails['AdvanceReward']['bait_by_level'])[:i].sum()*(bool(mask&1))+np.array(rails['SuperReward']['bait_by_level'])[:i].sum()*(bool(mask&2)) for i in lev)/len(s)),purchased_pack_counts=pu[:,-1,:].mean(axis=0).tolist())
  logs[key+'_stats']=s;logs[key+'_days']=dy;logs[key+'_bp_levels']=bpl;logs[key+'_purchases']=pu
 for name,cap,policy,mask in [('free',0,[0,0,1,0,0],0),('small_advance',1498,[1,1,1,0,0],1),('medium_advance',17496,[4,1,1,0,0],1),('medium_super',17496,[4,1,1,0,0],2),('medium_both',17496,[4,1,1,0,0],3),('medium_none',17496,[4,1,1,0,0],0)]:
  q=None
  if name=='small_advance':q=np.zeros(22,np.int64);q[[0,4]]=1
  z=sim(1024,20262038,policy,cap,mask,q);retain(name,z,cap,mask,policy);print(name,cases[name]['fish'],cases[name]['level'],flush=True)
 # Compare BP, no BP, both prices and rod/batch/buy choices, rather than assuming BP wins.
 policies=[[rod,batch,order,assist,upfront] for rod in [0,1,2,3,4] for batch in [0,1] for order in [0,1] for assist in [0,1] for upfront in [0,1]]
 screen=[]
 for mask in range(4):
  winner=None
  for pol in policies:
   z=sim(64,20262138,pol,17496,mask);score=float(z[0][:,2].mean())
   if winner is None or score>winner[0]:winner=(score,pol)
  screen.append(dict(mask=mask,coin=winner[0],policy=winner[1]));pol=winner[1];z=sim(1024,20262238,pol,17496,mask);retain('best_'+str(mask),z,17496,mask,pol);print('best',mask,cases['best_'+str(mask)]['coin'],flush=True)
 np.savez_compressed(OUT/'BP逐日重放.npz',**logs)
 # Audit candidate business keys and source-native group*100+level IDs.
 specs=[('Pack__Pack','ID',4903130,2),('ActvBattlePassScore__BattlePassScore','ID',9230,1),('ActvBattlePassScore__BattlePassScoreReward','Group',9230,1),('Reward__Reward','RewardID',82062700,60),('Reward__Reward','ID',41009700,100),('ActvScore__ActvScoreTask','ID',9300,1)]
 ids=[];audit=[]
 for table,col,start,count in specs:
  sets={b:{x[col] for x in tab(rv,table)[0] if col in x} for b,rv in refs.items()}
  while any(str(k) in st for st in sets.values() for k in range(start,start+count)):start+=count
  vals=list(range(start,start+count));assert col!='ID' or table!='ActvScore__ActvScoreTask' or start<10000
  ids.append(dict(table=table,column=col,values=vals,reserved=False));audit.extend(dict(branch=b,commit=refs[b],table=table,column=col,values=vals,collision=any(str(k) in st for k in vals)) for b,st in sets.items())
 group=next(x['values'][0] for x in ids if x['table']=='ActvBattlePassScore__BattlePassScoreReward');vals=[group*100+i for i in range(1,21)]
 for b,rv in refs.items():
  st={x['ID'] for x in tab(rv,'ActvBattlePassScore__BattlePassScoreReward')[0]};audit.append(dict(branch=b,commit=rv,table='ActvBattlePassScore__BattlePassScoreReward',column='ID',values=vals,collision=any(str(k) in st for k in vals)))
 assert not any(x['collision'] for x in audit)
 d=dict(status='PROPOSAL_ONLY_NOT_CONFIGURED',coin_usd=.048,source_branch=rev,branches=refs,source={'ao':ao,'bp':bp,'all_levels':all_levels,'reference_group':'176','rewards':rw,'packs':packs,'prices':prices,'tasks':tasks},source_sha256=hashes,source_names={k:names.get(k,k) for k in set().union(*(x['source_total'] for x in rails.values()))},valuation={k:valuation[k] for k in set().union(*(x['source_total'] for x in rails.values())) if k in valuation},bait_ev_usd=ev,valuation_scope='罗盘V=$1仅旧工具面值情景，官方值为空；其他养成物按官方摘录，未知外显不当0；最终等ROI不放行',levels=lvl,rails=rails,schemes=schemes,experience_per_bait=200,cases=cases,screen=screen,screen_policy_count=len(policies),screen_players=64,gate100_control=json.loads((OUT/'100分每饵_对照.json').read_text(encoding='utf-8')),screen_objective='same budget maximum raw50/50 fish coins among enumerated policies, not material/fullROI optimal',candidate_ids=ids,level_row_ids=vals,id_audit=audit,source_count_semantics='ACCUMULATE: Count是至下一级增量，Lv1零分，Lv20累计36000。新鱼饵每饵200分，满级180饵，不继承旧日常XP',double_rule='Super仅让领取时仍未领的Free翻倍，不解锁Advance；模拟BP先于Lv1购买，避免把已领免费奖追溯翻倍',simulation_scope='7日完整现金预算期初可用；BP先购，已达等级即领奖。源概率/首返/成长/50_50/竿倍率不变，旧2.99罐仍在；未叠三档新罐/拼图/每日返5饵/1%发币/65BP币/39累充',configuration_written=False,basis_model_sha256=sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json'),emission_model_sha256=sha(ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json'),replay_script_sha256=sha(simpath))
 (OUT/'BP模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'bait':{k:v['bait_total'] for k,v in rails.items()},'ID_checks':len(audit),'emote':names.get('15490'),'schemes':schemes},ensure_ascii=False))
if __name__=='__main__':main()
