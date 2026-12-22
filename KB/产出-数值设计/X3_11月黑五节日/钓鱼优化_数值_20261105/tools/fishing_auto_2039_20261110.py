"""New automatic single-fish policy derived from frozen basis, with paired replay."""
from pathlib import Path
import json,hashlib,subprocess
import numpy as np
from fishing_basis_inputs_20261109 import inputs
from fishing_basis_sim_20261109 import run_basis
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/最高竿自动逐条_2039'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 OUT.mkdir(exist_ok=True);base=ROOT/'基础收益表_20261109';steady=json.loads((base/'data/steady.json').read_text(encoding='utf-8'));per=json.loads((base/'data/perlevel.json').read_text(encoding='utf-8'));basis,args=inputs()
 farms={}
 for farm in ['21760001','21760002']:
  f=steady[farm+'|免费竿|cur|cur'];o=steady[farm+'|跳过动画竿|conf|cur'];target=f['hit']+f['comp'];free=f['point']+target;auto=2*f['point']+target
  farms[farm]=dict(point=f['point'],hit=f['hit'],complete=f['comp'],free_coin=free,auto_coin=auto,free_usd=free*.048,auto_usd=auto*.048,old50_coin=o['point']+o['hit']+o['comp'],old50_usd=(o['point']+o['hit']+o['comp'])*.048,target_ratio=1,point_ratio=2)
 new_raw=json.loads((base/'data/newplayer.json').read_text(encoding='utf-8'));newplayer=[]
 for n,x in new_raw['免费竿'].items():
  count=int(n);newplayer.append(dict(n=count,free_coin_per_bait=sum(x[k] for k in ['point','hit','comp'])/count,auto_coin_per_bait=(2*x['point']+x['hit']+x['comp'])/count))
 levels=[]
 for level in range(1,9):
  f=per[str(level)+'|免费竿'];o=per[str(level)+'|跳过动画竿'];target=f['hit']+f['comp'];free=f['point']+target;auto=2*f['point']+target
  levels.append(dict(level=level,free_point=f['point'],hit=f['hit'],complete=f['comp'],free_coin=free,auto_coin=auto,old50_coin=o['point']*2+o['hit']+o['comp'],round_bait=f['bait_per_round']))
 costs=[];canonical=farms['21760001']['auto_usd']
 for pack in basis['catalog']:
  if pack['sku']=='4903085':continue # BP contains multiple rails/materials; no invented per-bait cash split.
  gross=pack['cents']/100/pack['bait'];costs.append(dict(sku=pack['sku'],name=pack['name'],cash=pack['cents']/100,bait=pack['bait'],gross_cost=gross,free_return=farms['21760001']['free_usd']/gross,auto_return=canonical/gross))
 # Offline clone changes only the highest-rod batching branch. Lower rods are byte-for-byte identical.
 src=Path(__file__).with_name('fishing_basis_sim_20261109.py');text=src.read_text(encoding='utf-8');a='batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 50';assert text.count(a)==1;text=text.replace('def run_basis(','def run_auto(',1).replace(a,'batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 1',1)
 simpath=Path(__file__).with_name('fishing_auto_replay_20261110.py');simpath.write_text(text,encoding='utf-8');from fishing_auto_replay_20261110 import run_auto
 daily=np.array([x['daily_limit'] for x in basis['catalog']],np.int64);q=args[10].copy();logs={};checks=[]
 def sim(fn,policy,bonus=1):return fn(128,20262039,np.array(policy,np.int64),0,*args,budget_cents=17496,purchase_quota=q,bp_mode=1,pack_coins=np.zeros(22,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array([20,22,24,28],np.int64),graph_coins=np.zeros(4,np.int64),goals=np.zeros(0,np.int64),target_mode=1,confirmed_bonus=bonus,daily_limits=daily)
 manual=sim(run_basis,[3,0,1,1,1]);auto=sim(run_auto,[3,1,1,1,1]);old50=sim(run_basis,[3,1,1,1,1]);no_bonus=sim(run_auto,[3,1,1,1,1],0)
 checks.append(dict(name='highest automatic equals old manual-single on same full path',passed=all(np.array_equal(manual[i],auto[i]) for i in [0,1,3,4,5,6])))
 checks.append(dict(name='point x2 only target and first rewards unchanged',passed=np.array_equal(auto[0][:,3],no_bonus[0][:,3]*2) and all(np.array_equal(auto[0][:,i],no_bonus[0][:,i]) for i in [1,4,5,6,15,17]) and np.all(auto[0][:,2]>=no_bonus[0][:,2])))
 for rod in [1,2]:
  pol=[rod,1,1,0,0];x=sim(run_basis,pol);y=sim(run_auto,pol);checks.append(dict(name='rod'+str(rod)+' all states unchanged',passed=all(np.array_equal(x[i],y[i]) for i in [0,1,3,4,5,6])));logs['rod'+str(rod)+'_old_stats']=x[0];logs['rod'+str(rod)+'_new_stats']=y[0]
 for name,z in [('old_manual',manual),('new_auto',auto),('old50',old50),('no_bonus',no_bonus)]:
  logs[name+'_stats']=z[0];logs[name+'_days']=z[1];logs[name+'_purchases']=z[3]
 np.savez_compressed(OUT/'逐条配对验证.npz',**logs);assert all(x['passed'] for x in checks)
 reg={name:dict(cash=z[0][:,0].mean()/100,fish=z[0][:,1].mean(),coin=z[0][:,2].mean(),rounds=z[0][:,6].mean(),actions=z[0][:,7].mean()) for name,z in [('old_manual',manual),('new_auto',auto),('old50',old50),('no_bonus',no_bonus)]}
 p=json.loads((ROOT/'收口_20261109/存钱罐_大富翁对齐_2037/存钱罐模型.json').read_text(encoding='utf-8'));bp=json.loads((ROOT/'收口_20261109/BP_大富翁对齐_2038/BP模型.json').read_text(encoding='utf-8'));linked=[]
 for i,t in enumerate(p['tiers']):
  fixed=t['gem']/500+t['vip100_item']*.4;linked.append(dict(module='存罐'+str(i+1),bait=t['bait'],cash=t['price'],old_roi=t['roi_by_rod']['跳过动画竿'],new_roi=(fixed+t['bait']*canonical)/t['price']))
 for t in bp['schemes'][1:]:linked.append(dict(module=['无','BP高级','BP至尊（含额外免费）','BP双购（含额外免费）'][t['mask']],bait=t['bait_increment'],cash=t['price'],old_roi=t['fishing_roi_by_rod_lower_bound']['跳过动画竿'],new_roi=(t['source_known_other_increment']+t['bait_increment']*canonical)/t['price']))
 path='client/Assets/Scripts/CSSharedHotfix/Common/Utils/FishingGameRodRules.cs';raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',basis['source_commit']+':'+path])
 discussion=ROOT.parent/'钓鱼优化方向_讨论记录_20261105.md';d=dict(status='USER_DECISION_AUTO_SINGLE_NOT_IMPLEMENTED',coin_usd=.048,auto_count_per_settlement=1,auto_continuous=True,skip_animation=True,stop_when='鱼饵不足或玩家停止，当前一条事务结算后不再开下一条',point_multiplier=2,target_multiplier=1,first_reward_multiplier=1,farms=farms,levels=levels,newplayer=newplayer,costs=costs,linked_fixed_rewards=linked,paired_checks=checks,paired_paths=reg,paired_players=128,regression_scope='老单档BP/旧2.99罐/原50_50奖励与已有竿倍率，同一随机种子；只隔离最高竿50批→1条，非新BP/罐/拼图合并全活动重算',source_paths={str(base/'data/steady.json'):sha(base/'data/steady.json'),str(base/'data/perlevel.json'):sha(base/'data/perlevel.json'),str(base/'data/newplayer.json'):sha(base/'data/newplayer.json'),str(src):sha(src),str(discussion):sha(discussion)},source_rod_rule_path=path,source_rod_rule_sha256=hashlib.sha256(raw).hexdigest(),source_commit=basis['source_commit'],configuration_written=False,lower_rods_changed=False,downstream_scope='保留原赠饵提案数量，不因自动权益提高反向削奖；列最高自动稳态ROI重估，旧50批下游路径结果不冒充新权益全过程',basis_model_sha256=sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json'),emission_model_sha256=sha(ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json'))
 for x in checks:x['passed']=bool(x['passed'])
 (OUT/'自动竿模型.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'main_auto':farms['21760001'],'paired_checks':checks,'paired_paths':reg},ensure_ascii=False))
if __name__=='__main__':main()
