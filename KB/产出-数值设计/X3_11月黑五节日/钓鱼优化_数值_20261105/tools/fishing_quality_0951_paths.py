"""Representative-path calibration A, with no new cumulative-cash reward mechanism."""
from pathlib import Path
import json,hashlib,itertools
import numpy as np
from scipy.optimize import linprog
from fishing_basis_inputs_20261109 import inputs
from fishing_box_reference_20261109 import reference
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/品质三目标与逐条_0951'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replay():
 p=ROOT/'tools/fishing_rank_replay_20261110.py';s=p.read_text('utf8')
 edits=[('def run_rank(','def run_quality('),('bp_gates=None,horizon=7):','bp_gates=None,horizon=7,ordinary_coin_bps=5000,target_coin_bps=100):'),('np.zeros((n,23))','np.zeros((n,34))'),('stock=0;aid=0;cash=0;caught=0;rod=0;xp=0;freelevel=0;paidlevel=0','stock=0;aid=0;cash=0;caught=0;rod=0;xp=0;freelevel=0;paidlevel=0\n        carry_o=0;carry_t=0;carry_s=0'),('if policy[1]:batch=1 if rod==0 else 5 if rod==1 else 10 if rod==2 else 1','batch=1 # Ordered per-fish kernel; request grouping never changes this state transition.'),('opart=allpoint*mult//10000;bpart=gain;cpart=complete','carry_o+=allpoint*mult*ordinary_coin_bps\n                opart=carry_o//100000000;carry_o%=100000000\n                carry_t+=gain*target_coin_bps\n                bpart=carry_t//10000;carry_t%=10000\n                carry_t+=complete*target_coin_bps\n                cpart=carry_t//10000;carry_t%=10000\n                stats[player,23+oq]+=int(done);stats[player,26+oq]+=new\n                stats[player,32]+=gain;stats[player,33]+=complete'),('shadow=allpoint*mult//10000','carry_s+=allpoint*mult\n                shadow=carry_s//10000;carry_s%=10000'),('oq,wanted=draw_targets(level,quality,prob,qweights);mask=0','refresh_level=0\n                    for j in range(8):\n                        if caught>=thresholds[j]:refresh_level=j\n                    oq,wanted=draw_targets(refresh_level,quality,prob,qweights);mask=0'),('stats[player,17]=stock;stats[player,22]=freelevel','stats[player,17]=stock;stats[player,22]=freelevel\n        stats[player,29]=carry_o;stats[player,30]=carry_t;stats[player,31]=carry_s')]
 for a,b in edits:
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
 p=ROOT/'tools/fishing_quality_0951_replay.py';p.write_text(s,encoding='utf8');return p
def main():
 OUT.mkdir(parents=True,exist_ok=True);rp=replay()
 from fishing_quality_0951_replay import run_quality
 basis,args=inputs();curve=json.loads((OUT/'品质曲线精算.json').read_text('utf8'));qw=np.array(curve['target_fish_quality_weights'],np.int64);bpfile=ROOT/'收口_20261109/BP_大富翁对齐_2038/BP模型.json';bp=json.loads(bpfile.read_text('utf8'));rails=bp['rails'];gates=np.array([x['cumulative_xp'] for x in bp['levels']],np.int64);cat=basis['catalog'];ncat=len(cat);daily=np.array([x['daily_limit'] for x in cat],np.int64)
 def run(n,seed,cap,mask,policy,quota=None,trace=False):
  a=list(args);a[6]=qw;a[7]=a[7].copy();a[7][4]=[0,999,1999,2998][mask];a[12]=np.array(rails['FreeReward']['bait_by_level'],np.int64)*(2 if mask&2 else 1);a[13]=np.zeros(20,np.int64)
  if mask&1:a[13]+=np.array(rails['AdvanceReward']['bait_by_level'],np.int64)
  if mask&2:a[13]+=np.array(rails['SuperReward']['bait_by_level'],np.int64)
  a[14]=np.zeros(20,np.int64);q=a[10].copy() if quota is None else quota.copy();q[4]=int(mask>0);q[5]=0
  z=run_quality(n,seed,np.array(policy,np.int64),0,*a,budget_cents=cap,purchase_quota=q,bp_mode=1 if mask else -1,pack_coins=np.zeros(ncat,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array([20,22,24,28],np.int64),graph_coins=np.zeros(4,np.int64),goals=np.zeros(0,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=daily,bp_gates=gates,ordinary_coin_bps=curve['ordinary_coin_bps'],target_coin_bps=curve['target_coin_bps'],trace_player=0 if trace else -1)
  stats,days,tr,purchases,bpl,unique,w,events=z
  assert np.allclose(stats[:,3]*1e8+stats[:,29],(stats[:,21]*10000+stats[:,31])*curve['ordinary_coin_bps'])
  assert np.array_equal((stats[:,4]+stats[:,5])*10000+stats[:,30],(stats[:,32]+stats[:,33])*curve['target_coin_bps'])
  f=purchases[:,-1,:].astype(float);f[:,4]=0;f=np.column_stack([f,np.full(n,int(bool(mask&1))),np.full(n,int(bool(mask&2)))])
  return {'stats':stats,'days':days,'purchases':purchases,'bp_levels':bpl,'unique':unique,'wallet':w,'trace':tr,'features':f,'mask':mask,'policy':policy,'cap':cap,'quota':q,'reference':reference(int(round(stats[:,0].mean()))),'seed':seed}
 zero=np.zeros(ncat,np.int64);small=zero.copy();small[[0,14]]=1;sm_bp=zero.copy();sm_bp[0]=1
 fixed={'free':run(1024,20260951,0,0,[0,0,1,0,0],zero),'small':run(1024,20260951,998,0,[1,1,1,0,0],small),'small_bp':run(1024,20260951,1498,1,[1,1,1,0,0],sm_bp),'general':run(1024,20260951,17496,1,[4,1,1,0,0])}
 # A finite purchase grid, including both independent BP tracks and the $49.99 all-rods pack.
 screens=[]
 for mask in range(4):
  for rod,buy,early in itertools.product(range(5),[0,1],[0,1]):screens.append(run(128,20261951,17496,mask,[rod,1,buy,0,early]))
 freegrant=int(round(fixed['free']['reference']['medals']-fixed['free']['stats'][:,2].mean()));assert freegrant>=0
 # Separate BP rails are actual grant locations; virtual model slot4 is never a proposed SKU.
 names=[x['name'] for x in cat]+['BP进阶Lv1新增币','BP豪华Lv1新增币'];prices=np.array([x['cents']/100 for x in cat]+[9.99,19.99]);labels=[]
 for i,x in enumerate(cat):labels.append('SUPPLY_'+str(x['cents']) if i>=14 else str(x['sku']))
 labels+=['BP_ADVANCE','BP_SUPER'];groups=list(dict.fromkeys(labels));T=np.zeros((ncat+2,len(groups)))
 for i,k in enumerate(labels):T[i,groups.index(k)]=1
 prior=np.array([max(prices[i] for i,k in enumerate(labels) if k==g)*25 for g in groups]);bound=np.array([max(prices[i] for i,k in enumerate(labels) if k==g)*60 for g in groups]);bound[groups.index(str(cat[4]['sku']))]=0;bound[groups.index(str(cat[5]['sku']))]=0
 def baseline(z):return z['stats'][:,2].mean()+freegrant*(1+bool(z['mask']&2))
 def fit(winner):
  eq=[];ys=[]
  for z in [fixed['small'],fixed['small_bp'],fixed['general'],screens[winner]]:
   eq.append(z['features'].mean(axis=0)@T);ys.append(z['reference']['medals']-baseline(z))
  A=[];B=[]
  for z in screens:
   A.append(z['features'].mean(axis=0)@T);B.append(z['reference']['medals']*1.03-baseline(z))
  # L1 proximity to a smooth per-dollar prior. Bounds are not claims of a global optimum.
  ng=len(groups);I=np.eye(ng);AA=np.r_[np.c_[I,-I],np.c_[-I,-I],np.c_[np.array(A),np.zeros((len(A),ng))]];bb=np.r_[prior,-prior,B]
  result=linprog(np.r_[np.zeros(ng),1/np.maximum(1,prior)],A_ub=AA,b_ub=bb,A_eq=np.c_[eq,np.zeros((len(eq),ng))],b_eq=ys,bounds=[(0,float(c)) for c in bound]+[(0,None)]*ng,method='highs')
  if not result.success:return None,result.message
  return T@result.x[:ng],None
 winner=int(np.argmax([baseline(z) for z in screens]));coeff,error=fit(winner)
 if coeff is None:
  # Representative A explicitly accepts nonrepresentative departures; do not add a cash schedule.
  raise RuntimeError('Representative calibration not feasible with current constraints: '+error)
 for _ in range(3):
  new=int(np.argmax([baseline(z)+z['features'].mean(axis=0)@coeff for z in screens]))
  if new==winner:break
  winner=new;coeff,error=fit(winner);assert coeff is not None,error
 grants=(5*np.floor(coeff/5+.5)).astype(np.int64)
 # Freeze rounded payouts first, then choose the highest realised currency output in the grid.
 # A fit iteration may change its own winner; never report the stale pre-rounding candidate.
 winner=int(np.argmax([baseline(z)+z['features'].mean(axis=0)@grants for z in screens]))
 fixed['optimal']=screens[winner]
 specs=[('free',0,0,[0,0,1,0,0],zero),('small',998,0,[1,1,1,0,0],small),('small_bp',1498,1,[1,1,1,0,0],sm_bp),('general',17496,1,[4,1,1,0,0],None),('optimal',17496,fixed['optimal']['mask'],fixed['optimal']['policy'],None)]
 for key,cap,mask,policy,quota in specs:fixed[key]=run(2048,20262951,cap,mask,policy,quota,True)
 for key,cap,policy,quota in [('accepted_single_499',499,[1,1,1,0,1],np.eye(1,ncat,0,dtype=np.int64)[0]),('accepted_double_2498',2498,[2,1,1,0,1],np.array([1,1]+[0]*(ncat-2),np.int64))]:fixed[key]=run(2048,20262951,cap,0,policy,quota,True)
 cases={};ledger={}
 for key,z in fixed.items():
  s=z['stats'];gift=z['features']@grants;free=np.full(len(s),freegrant*(1+bool(z['mask']&2)));coin=s[:,2]+gift+free;ref=z['reference'];purchased=z['purchases'][:,-1].mean(axis=0)
  cases[key]={'cash':float(s[:,0].mean()/100),'fish':float(s[:,1].mean()),'ordinary_coin':float(s[:,3].mean()),'hit_coin':float(s[:,4].mean()),'completion_coin':float(s[:,5].mean()),'game_coin':float(s[:,2].mean()),'gift_coin':float(gift.mean()),'free_bp_coin':float(free.mean()),'coin':float(coin.mean()),'usd':float(coin.mean()*.048),'rounds':float(s[:,6].mean()),'rounds_by_quality':s[:,23:26].mean(axis=0).tolist(),'reference_medals':ref['medals'],'reference_cash':ref['cash'],'relative_error':float(coin.mean()/ref['medals']-1),'p10_p50_p90':np.quantile(coin,[.1,.5,.9]).tolist(),'purchases':purchased.tolist(),'policy':z['policy'],'bp_mask':z['mask'],'bp_free_full_rate':float((z['bp_levels'][:,-1,0]>=20).mean()),'players':len(s),'scope':'accepted diagnostic' if key.startswith('accepted_') else 'representative A'}
  for n in ['stats','days','purchases','bp_levels','unique','wallet','features','trace']:ledger[key+'__'+n]=z[n]
  ledger[key+'__final_coin']=coin
 screenrows=[]
 for z in screens:screenrows.append({'policy':z['policy'],'bp_mask':z['mask'],'cash':float(z['stats'][:,0].mean()/100),'fish':float(z['stats'][:,1].mean()),'coin':float(baseline(z)+z['features'].mean(axis=0)@grants),'relative_error':float((baseline(z)+z['features'].mean(axis=0)@grants)/z['reference']['medals']-1),'purchases':z['purchases'][:,-1].mean(axis=0).tolist()})
 np.savez_compressed(OUT/'品质逐条路径账本.npz',**ledger)
 d={'status':'REPRESENTATIVE_A_QUALITY_ONLY_CANDIDATE','case_order':list(cases),'cases':cases,'free_bp_level1_coin':freegrant,'free_bp_super_double_in_model':True,'grant_units':[{'index':i,'sku':cat[i]['sku'] if i<ncat else '4903130' if i==ncat else '4903131','name':names[i],'price':float(prices[i]),'coin':int(grants[i]),'scope':'virtual slot unused' if i in [4,5] else 'existing reward or proposed BP Lv1'} for i in range(ncat+2)],'screen':screenrows,'screen_n':128,'screen_candidates':len(screens),'validated_n':2048,'accepted_small_path_deviations':['accepted_single_499','accepted_double_2498'],'no_cumulative_cash_mechanism':True,'no_level_reward_lookup':True,'ordinary_coin_bps':curve['ordinary_coin_bps'],'target_coin_bps':curve['target_coin_bps'],'coin_usd':.048,'basis_input_sha256':sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json'),'bp_model_sha256':sha(bpfile),'replay_sha256':sha(rp),'scope':'7days, Farm21760001, perfect catches, prompt first/BP claims. BP two-track candidate51/89/326, 200XP/fish; source fish/first refunds unchanged. All assistance deliberately used in single mode before ordinary bulk actions, preserving actual one-assist-one-fish semantics. No new piggy/puzzle/daily/cumulative cash grants. Coin-only common-marker comparison, not full-event ROI or global optimum. Train128/fixed1024; coefficients frozen before seed20262951 validation2048.','configuration_written':False}
 (OUT/'品质逐条代表路径.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'free_bp_coin':freegrant,'main':{k:(round(v['cash'],2),round(v['coin'],3),round(v['relative_error']*100,3)) for k,v in cases.items()},'grants':[(x['sku'],x['coin']) for x in d['grant_units']]},ensure_ascii=False))
if __name__=='__main__':main()
