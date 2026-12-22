"""Read source puzzle and replay declared fishing paths with optional feedback; KB only."""
from pathlib import Path
import csv,io,json,subprocess,hashlib
import numpy as np
from fishing_basis_inputs_20261109 import inputs
from fishing_puzzle_sim_20261109 import run_with_puzzle
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/活跃拼图_2001'
SRC='9c3b59b31e74edf36efd023d34da4d296acb5c30';WT=r'C:\x3-project'

def main():
 OUT.mkdir(exist_ok=True);manifest={}
 def tab(name):
  raw=subprocess.check_output(['git','-C',WT,'show',SRC+':gdconfig/tsv/'+name+'.tsv']);manifest[name]=hashlib.sha256(raw).hexdigest();a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
  return [{k:v for k,v in zip(a[5],x) if k and not k.startswith('列') and v} for x in a[6:] if x and x[0].isdigit()]
 source={}
 for name,key,val in [('ActvOnline__ActvOnline','ID','101845'),('ActvPuzzle__ActvPuzzle','ID','1845'),('ActvPuzzle__ActvPuzzleTask','Group','116'),('ActvPuzzle__ActvPuzzleReward','Group','1116'),('ActvOnline__ActvGroupSchedule','ID','10806')]:source[name]=[x for x in tab(name) if x.get(key)==val]
 reward=tab('Reward__Reward');source['Reward__Reward']=[x for x in reward if x.get('RewardID') in ['1085021','1085022','1085023']]
 types=tab('TaskType__TaskType');source['task_types']=[{k:x[k] for k in ['ID','EnumName','EventTxt'] if k in x} for x in types if x['ID'] in ['321','440','441','442','443','271','451','466','800','901']]
 prices={x['Id']:int(x['Dollar']) for x in tab('Pack__PackPrice')};pack={x['ID']:x for x in tab('Pack__Pack')}
 source['gross_supply_pair']=[]
 for pid,item in [('208504','8501001'),('4903078','9201070')]:
  p=pack[pid];rr=[x for x in reward if x['RewardID']==p.get('Content')];source['gross_supply_pair'].append({'pack':pid,'cash_cents':prices[p['Price']],'units':sum(int(x['MinNum']) for x in rr if x.get('ItemID')==item),'item':item,'diamond':sum(int(x['MinNum']) for x in rr if x.get('ItemID')=='1002'),'vip':sum(int(x['MinNum']) for x in rr if x.get('ItemID')=='2022')})
 src_card=next(x for x in tab('MemorialCard__MemorialCard') if x['ID']=='111');source['card111']={k:src_card[k] for k in ['ID','Name','PropertyGroup'] if k in src_card}
 d,args=inputs();modelpath=ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json';model=json.loads(modelpath.read_text(encoding='utf-8'));old=np.load(modelpath.with_name('基础表逐批总账.npz'))
 n=model['players_per_case'];goals=np.array(model['goals'],np.int64);cat=d['catalog'];zero=np.zeros(len(cat),np.int64);fc=np.zeros(20,np.int64);gg=np.array(d['collection_gates'],np.int64);gc=np.zeros(4,np.int64);dl=np.array([x['daily_limit'] for x in cat],np.int64)
 cases={};ledger={};checks=[]
 for key,z in model['cases'].items():
  if key.startswith('current_'):continue
  results=[]
  for enabled in [0,1]:
   ms=np.full((n,len(goals),3),-1.)
   raw=run_with_puzzle(n,model['validation_seed'],np.array(z['policy'],np.int64),0,*args,trace_player=0,budget_cents=z['cap'],purchase_quota=np.array(z['quota'],np.int64),milestones=ms,bp_mode=z['bp_mode'],pack_coins=zero,free_coins=fc,graph_gates=gg,graph_coins=gc,goals=goals,target_mode=1,confirmed_bonus=1,daily_limits=dl,puzzle_enabled=enabled)
   results.append(raw)
   if enabled:
    for k,v in zip(['stats','days','trace','purchases','bp_levels','uniques','wallet','events','puzzle_daily'],raw):ledger[key+'__'+k]=v
   else:
    checks.append({'name':key+' disabled exact baseline','passed':all(np.array_equal(raw[i],old[key+'__'+name]) for i,name in [(0,'stats'),(1,'days'),(3,'purchases'),(4,'bp_levels'),(5,'unique'),(6,'wallet')])})
  before,after=results;s,days,trace,bu,bpl,u,w,events,pd=after;end=pd[:,-1];full=end[:,3];cash=s[:,0]/100
  # New rewards are bait and physical material, not direct fish coins.
  added_coin=w[:,-1]-before[6][:,-1];delta_cash=(s[:,0]-before[0][:,0])/100
  added_value=added_coin*.048+full*30
  completion_day=np.array([next((day+1 for day in range(7) if pd[i,day,3]),0) for i in range(n)])
  cases[key]={'label':z['label'],'cash_before':float(before[0][:,0].mean()/100),'cash_after':float(cash.mean()),'same_cash_all_players':bool(np.all(delta_cash==0)),'fish_before':float(before[0][:,1].mean()),'fish_after':float(s[:,1].mean()),'coin_before':float(before[6][:,-1].mean()),'coin_after':float(w[:,-1].mean()),'added_game_coin':float(added_coin.mean()),'added_coin_usd':float(added_coin.mean()*.048),'cells':float(end[:,0].mean()),'cells_quantiles':np.quantile(end[:,0],[.1,.5,.9]).tolist(),'lines':float(end[:,1].mean()),'bait':float(end[:,2].mean()),'completion_rate':float(full.mean()),'completion_day_mean':None if not full.any() else float(completion_day[completion_day>0].mean()),'card':float(full.mean()),'universal_token':float(full.mean()*2),'diamond':float(full.mean()*5000),'known_material_value':float(full.mean()*30),'additional_value':float(added_value.mean()),'incremental_reward_over_route_cash':None if not cash.mean() or np.any(delta_cash!=0) else float(added_value.mean()/cash.mean()),'daily_cells':pd[:,:,0].mean(axis=0).tolist(),'daily_bait':pd[:,:,2].mean(axis=0).tolist(),'daily_full_rate':pd[:,:,3].mean(axis=0).tolist(),'daily_fish':np.cumsum(days[:,:,0],axis=1).mean(axis=0).tolist(),'policy':z['policy'],'quota':z['quota'],'cap':z['cap'],'bp_mode':z['bp_mode']}
  # The finite gift loop must conserve every bait and each grant once.
  used=days[:,:,0].sum(axis=1);expected=days[:,:,3:7].sum(axis=(1,2))+end[:,2]-s[:,17]
  checks.extend([{'name':key+' bait feedback conservation','passed':bool(np.array_equal(used,expected))},{'name':key+' max25 cells10 lines40 bait','passed':bool(np.all(end[:,0]<=25)&np.all(end[:,1]<=10)&np.all(end[:,2]<=40))},{'name':key+' gift quantity identity','passed':bool(np.array_equal(end[:,2],end[:,0]+end[:,1]+5*end[:,3]))},{'name':key+' no direct fishcoin payout','passed':bool(np.array_equal(s[:,2],w[:,-1]))},{'name':key+' no free full unlock','passed':bool(np.all(full[s[:,0]==0]==0))}])
  print('replayed',key,flush=True)
 source['source_sha256']=manifest;source['commit']=SRC;source['paid_gate_source_price_cents']=prices['105']
 proposal={'grid':5,'login_thresholds':[1,2,3,4,5],'bait_spend_thresholds':[5,10,15,20,25,30,40,50,60,70,80,90,100,120,150,200,250,300,400],'paid_last_cell_min_cents':499,'finish_cost_diamond':1500,'unskippable_cells':[0,24],'cell_bait':1,'line_bait':1,'complete_bait':5,'complete_card':1,'complete_token':2,'complete_diamond':5000,'card_budget_before':22,'card_budget_after_proposal':23,'card_upgrade_cost':20,'threshold_status':'PROPOSAL_NOT_APPROVED','no_shortcut_in_simulation':True}
 out={'version':'20261109_2001_fishing_active_puzzle_proposal','status':'PROPOSAL_ONLY_NOT_CONFIGURED','source':source,'proposal':proposal,'cases':cases,'n':n,'seed':model['validation_seed'],'basis_model':str(modelpath),'basis_model_sha256':hashlib.sha256(modelpath.read_bytes()).hexdigest(),'coin_usd':.048,'checks':checks,'configuration_written':False,'source_refs':{'dev':'origin/dev','df':'origin/dev_festival','qa':'origin/qa','id_collision_checked':False,'note':'ID尚未分配、不占号；43落表前必须在dev/df/qa同时检查行ID、组ID与引用，不能将本方案当查重已通过。'}}
 out['implementation_sha256']={str(ROOT/'tools'/name):hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest() for name in ['fishing_puzzle_sim_20261109.py','fishing_puzzle_proposal_20261109.py','fishing_puzzle_report_20261109.py','render_fishing_with_puzzle_20261109.py']}
 assert all(x['passed'] for x in checks),[x for x in checks if not x['passed']]
 np.savez_compressed(OUT/'拼图联动总账.npz',**ledger);(OUT/'活跃拼图模型.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'passed':True,'checks':len(checks),'cases':{k:{f:z[f] for f in ['cash_before','cash_after','cells','lines','bait','completion_rate','added_game_coin','incremental_reward_over_route_cash']} for k,z in cases.items()}},ensure_ascii=False))
if __name__=='__main__':main()
