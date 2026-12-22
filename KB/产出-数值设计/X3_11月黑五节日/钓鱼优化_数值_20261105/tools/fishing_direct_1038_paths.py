"""Direct coins, regular task BP, no gift currency, finite valid purchase paths."""
from pathlib import Path
import json,itertools,hashlib
import numpy as np
from fishing_direct_1038_inputs import ROOT,OUT,args
from fishing_box_reference_20261109 import reference
def make_replay():
 s=(ROOT/'tools/fishing_quality_0951_replay.py').read_text('utf8')
 edits=[('from fishing_experience_20261109 import draw_targets','from fishing_direct_1038_targets import draw_targets'),('LAST=np.array([12,23,45],np.int64)','LAST=np.array([11,22,45],np.int64)'),('def run_quality(','def run_direct('),('horizon=7,ordinary_coin_bps=5000,target_coin_bps=100):','horizon=7,daily_regular_score=0,bait_bp_score=20,round_weights=None):'),('np.zeros((n,34))','np.zeros((n,35))'),('draw_targets(0,quality,prob,qweights)','draw_targets(0,quality,prob,qweights,round_weights)'),('if caught*200>=gate:lev+=1','if daily_regular_score*(day+1)+caught*bait_bp_score>=gate:lev+=1'),('carry_o+=allpoint*mult*ordinary_coin_bps\n                opart=carry_o//100000000;carry_o%=100000000\n                carry_t+=gain*target_coin_bps\n                bpart=carry_t//10000;carry_t%=10000\n                carry_t+=complete*target_coin_bps\n                cpart=carry_t//10000;carry_t%=10000','carry_o+=allpoint*mult\n                stats[player,34]+=allpoint*mult\n                opart=carry_o//10000;carry_o%=10000\n                bpart=gain;cpart=complete'),('carry_s+=allpoint*mult\n                shadow=carry_s//10000;carry_s%=10000','shadow=opart+bpart+cpart # source TARGET_SCORE=1'),('if caught>=thresholds[j]:refresh_level=j','if caught-1>=thresholds[j]:refresh_level=j'),('draw_targets(refresh_level,quality,prob,qweights)','draw_targets(refresh_level,quality,prob,qweights,round_weights)')]
 for a,b in edits:assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
 p=ROOT/'tools/fishing_direct_1038_replay.py';p.write_text(s,encoding='utf8')
 original=(ROOT/'tools/exchange_cost_20261109.py').read_text('utf8');start=original.index('@njit(cache=True)\ndef draw_targets');end=original.index('\n@njit(cache=True)\ndef simulate',start);target=original[start:end]
 target=target.replace('def draw_targets(level,quality,prob,qweights):','def draw_targets(level,quality,prob,qweights,round_weights):').replace('u=np.random.random()*160\n    oq=0 if u<100 else 1 if u<150 else 2','u=np.random.random()*round_weights.sum()\n    oq=0 if u<round_weights[0] else 1 if u<round_weights[0]+round_weights[1] else 2')
 (ROOT/'tools/fishing_direct_1038_targets.py').write_text('import numpy as np\nfrom numba import njit\n'+target,encoding='utf8');return p
def main():
 p=make_replay()
 from fishing_direct_1038_replay import run_direct
 d=json.loads((OUT/'当前底数.json').read_text('utf8'));exact=json.loads((OUT/'直接发币曲线.json').read_text('utf8'));bp=json.loads((ROOT/'收口_20261110/BP常规积分_1038/BP常规积分模型.json').read_text('utf8'));rewards=json.loads((ROOT/'收口_20261109/BP_大富翁对齐_2038/BP模型.json').read_text('utf8'))['rails'];base=args(d);gates=np.array([x['total_score'] for x in bp['levels']],np.int64);nc=len(d['catalog']);daily=np.array([x['daily_limit'] for x in d['catalog']],np.int64)
 def run(n,seed,cap,mask,policy,regular,quota=None,trace=False,qweights=None,mix=None):
  a=[x.copy() for x in base];a[7][4]=[0,999,1999,2998][mask];a[6]=np.array(d['target_fish_weights'] if qweights is None else qweights,np.int64);free=np.array(rewards['FreeReward']['bait_by_level'],np.int64)*(2 if mask&2 else 1);paid=np.zeros(20,np.int64)
  if mask&1:paid+=np.array(rewards['AdvanceReward']['bait_by_level'],np.int64)
  if mask&2:paid+=np.array(rewards['SuperReward']['bait_by_level'],np.int64)
  a += [free,paid,np.zeros(20,np.int64)];q=a[10].copy() if quota is None else quota.copy();q[4]=int(mask>0);q[5]=0
  z=run_direct(n,seed,np.array(policy,np.int64),0,*a,budget_cents=cap,purchase_quota=q,bp_mode=1 if mask else -1,pack_coins=np.zeros(nc,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array([20,22,24,28],np.int64),graph_coins=np.zeros(4,np.int64),goals=np.zeros(0,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=daily,bp_gates=gates,daily_regular_score=regular,bait_bp_score=20,round_weights=np.array(d['round_weights'] if mix is None else mix,np.int64),trace_player=0 if trace else -1)
  s=z[0];assert np.allclose(s[:,3]*10000+s[:,29],s[:,34]);assert np.array_equal(s[:,4],s[:,32]) and np.array_equal(s[:,5],s[:,33]);assert np.array_equal(s[:,2],s[:,3]+s[:,4]+s[:,5]);assert np.array_equal(s[:,2],s[:,21])
  ref=reference(int(round(s[:,0].mean())));return {'z':z,'ref':ref,'policy':policy,'mask':mask,'cap':cap,'regular':regular}
 zero=np.zeros(nc,np.int64);small=zero.copy();small[[0,14]]=1;smbp=zero.copy();smbp[0]=1;single=zero.copy();single[0]=1;double=zero.copy();double[:2]=1
 specs=[('free',0,0,[0,0,1,0,0],1280,zero),('small',998,0,[1,1,1,0,0],2410,small),('small_bp',1498,1,[1,1,1,0,0],2410,smbp),('general',17496,1,[4,1,1,0,0],4000,None),('single_499',499,0,[1,1,1,0,1],2410,single),('double_2498',2498,0,[2,1,1,0,1],2410,double),('free_high_activity_control',0,0,[0,0,1,0,0],4000,zero)]
 runs={k:run(1024,20261038,c,m,pol,reg,q,True) for k,c,m,pol,reg,q in specs};screen=[]
 for mask in range(4):
  for rod,order,upfront in itertools.product(range(5),[0,1],[0,1]):
   pol=[rod,1,order,0,upfront];z=run(128,20261138,17496,mask,pol,4000);screen.append({'policy':pol,'mask':mask,'coin':float(z['z'][0][:,2].mean()),'cash':float(z['z'][0][:,0].mean()/100)})
 win=max(screen,key=lambda x:x['coin']);runs['optimal']=run(1024,20261238,17496,win['mask'],win['policy'],4000,trace=True)
 suggestion=exact['suggestion']
 if suggestion:
  runs['weight_option_free']=run(1024,20261038,0,0,[0,0,1,0,0],1280,zero,True,suggestion['fish_weights'],suggestion['round_weights'])
  runs['weight_option_general']=run(1024,20261038,17496,1,[4,1,1,0,0],4000,None,True,suggestion['fish_weights'],suggestion['round_weights'])
 cases={};ledger={}
 for key,v in runs.items():
  s,days,tr,pu,bpl,unique,w,events=v['z'];cash=s[:,0].mean()/100;coin=s[:,2].mean();ref=v['ref'];cases[key]={'cash':float(cash),'fish':float(s[:,1].mean()),'coin':float(coin),'ordinary':float(s[:,3].mean()),'hit':float(s[:,4].mean()),'complete':float(s[:,5].mean()),'rounds':float(s[:,6].mean()),'bp_level':float(bpl[:,-1,0].mean()),'bp_full_rate':float((bpl[:,-1,0]==20).mean()),'bp_mask':v['mask'],'policy':v['policy'],'regular_daily_score':v['regular'],'reference_medals':ref['medals'],'reference_cash':ref['cash'],'same_budget_coin_gap':float(coin/ref['medals']-1),'coins_per_actual_dollar':None if not cash else float(coin/cash),'reference_medals_per_actual_dollar':None if not ref['cash'] else float(ref['medals']/ref['cash']),'currency_value_usd':float(coin*.048),'p10_p50_p90':np.quantile(s[:,2],[.1,.5,.9]).tolist(),'purchases':pu[:,-1].mean(axis=0).tolist(),'players':len(s)}
  for name,a in [('stats',s),('days',days),('trace',tr),('purchases',pu),('bp_levels',bpl),('wallet',w),('unique',unique),('events',events)]:ledger[key+'__'+name]=a
 np.savez_compressed(OUT/'直接发币路径账本.npz',**ledger)
 result={'status':'DIRECT_COINS_NO_GIFT_CURRENCY','cases':cases,'screen':screen,'screen_candidates':len(screen),'screen_n':128,'validation_n':1024,'screen_seed':20261138,'validation_seed':20261238,'farm':d['farm'],'source_commit':d['source_commit'],'bp_model':'BP常规积分_1038：常规任务积分+20/饵，ScoreMode0；51/89/326饵沿既有奖励候选仅作情景，未确认现金等价','bp_bait_totals':{k:sum(v['bait_by_level']) for k,v in rewards.items()},'gift_coin':0,'free_bp_coin':0,'collection_coin':0,'piggy_enabled':False,'new_puzzle_daily_enabled':False,'scope':'7日，常规任务分每天先结算领奖，再逐条使用饵。手动单条/最高自动1均为实际允许路径；不假装×5/10跨升级整批掉落池与单条抽样完全相同。辅助逐条补首次图鉴，不额外奖励放大；首返及时领。仅兑换币，不含所有材料ROI。免费1280/小额2410/中大额4000日常分是明确行为情景，不是购买带来的经验或实测分布。','replay_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'configuration_written':False}
 (OUT/'直接发币路径.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:(round(x['cash'],2),round(x['fish'],2),round(x['coin'],2),round(x['same_budget_coin_gap']*100,2)) for k,x in cases.items()},ensure_ascii=False))
if __name__=='__main__':main()
