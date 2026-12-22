from pathlib import Path
import json,csv,io,subprocess,hashlib,sys,numpy as np
from fishing_basis_inputs_20261109 import inputs
from fishing_daily_sim_20261109 import run_daily_plan
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/每日礼包_活跃增强_2001'
MILD='--mild' in sys.argv
BAIT_PCT=120 if MILD else 140;GEM_PCT=68 if MILD else 36
if MILD:OUT=OUT/'温和20'
SOURCE='f32baeb0b1d5461a36b515cbfd4b76796fe02d2d'
def main():
 OUT.mkdir(exist_ok=True,parents=True);manifest={}
 def tab(n):
  raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',SOURCE+':gdconfig/tsv/'+n+'.tsv']);manifest[n]=hashlib.sha256(raw).hexdigest();a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));return [{k:v for k,v in zip(a[5],x) if k and not k.startswith('列') and v} for x in a[6:] if x and x[0].isdigit()]
 source={};ao=tab('ActvOnline__ActvOnline');ap=tab('ActvPack__ActvPack');pack={x['ID']:x for x in tab('Pack__Pack')};prices={x['Id']:int(x['Dollar']) for x in tab('Pack__PackPrice')};rw=tab('Reward__Reward')
 by={}
 for x in rw:by.setdefault(x['RewardID'],[]).append(x)
 def content(rid):
  d={}
  for x in by.get(rid,[]):
   if x.get('ItemType')=='1':d[x['ItemID']]=d.get(x['ItemID'],0)+int(x['MinNum'])
  return d
 for aid,gid in [('103015','3011'),('103016','3012'),('103017','3013')]:
  a=next(x for x in ao if x['ID']==aid);g=next(x for x in ap if x['ID']==gid);pp=[pack[x] for x in g['PackList'].split('|')]
  source[gid]={'ao':{k:a[k] for k in ['ID','ActvType','ContentID','TimeController','GroupId'] if k in a},'group':g,'packs':[{'sku':x['ID'],'cents':prices[x['Price']],'reward_id':x['Content'],'content':content(x['Content']),'limit':int(x['BuyCount']),'guild_gift':x.get('GuildGift','')} for x in pp],'final_content':content(g['FinalReward'])}
 source['fishing_direct']=[{'sku':str(k),'cents':prices[pack[str(k)]['Price']],'reward_id':pack[str(k)]['Content'],'content':content(pack[str(k)]['Content']),'limit':int(pack[str(k)]['BuyCount'])} for k in range(4903077,4903085)]
 basis,args0=inputs();cat=[dict(x) for x in basis['catalog']]
 for i,x in enumerate(source['3012']['packs']):cat.append(dict(sku=x['sku'],name='钓鱼同期开P2第'+str(i+1)+'日包',cents=x['cents'],bait=x['content']['9201070'],assist=0,diamond=x['content']['1002'],limit=1,daily_limit=0,gate=0,release_day=i+1))
 sizes=len(cat);arr=lambda k:np.array([x[k] for x in cat],np.int64)
 args=list(args0);args[7]=arr('cents');args[8]=arr('bait');args[9]=arr('assist');args[10]=arr('limit')
 dl=arr('daily_limit');release=np.array([x.get('release_day',0) for x in cat],np.int64);q0=np.zeros(sizes,np.int64)
 def quota(pairs):
  q=q0.copy()
  for k,v in pairs:q[k]=v
  return q
 defs=[('free','免费对照',0,[0,0,1,0,0],-1,q0.copy()),('bp','仅BP对照',999,[0,0,1,0,0],1,quota([(4,1)])),('daily_one','P2只买1包',499,[0,0,1,0,0],-1,quota([(22,1)])),('daily_five','P2五包全买',2495,[0,0,1,0,0],-1,quota([(i,1) for i in range(22,27)])),('own_seven','4.99专属每天1包',3493,[0,0,1,0,0],-1,quota([(14,7)])),('bp_own_seven','BP＋4.99专属七包',4492,[0,0,1,0,0],1,quota([(4,1),(14,7)])),('mid','BP＋中竿＋9.99专属七包',10490,[2,1,1,0,1],1,quota([(0,1),(1,1),(4,1),(15,7)]))]
 steady=json.loads((ROOT/'基础收益表_20261109/data/steady.json').read_text(encoding='utf-8'))
 ev=[]
 for key in ['21760001|免费竿|cur|cur','21760001|跳过动画竿|conf|cur']:
  x=steady[key];ev.append((x['point']+x['hit']+x['comp'])*.048)
 changed=source['3012']['packs']+source['fishing_direct'][:5];proposal=[]
 for x in changed:
  old=x['content'];oldbait=old['9201070'];newbait=oldbait*BAIT_PCT//100;oldgem=old['1002'];newgem=oldgem*GEM_PCT//100;cash=x['cents']/100
  proposal.append({'sku':x['sku'],'cents':x['cents'],'old_bait':oldbait,'new_bait':newbait,'old_diamond':oldgem,'new_diamond':newgem,'other_kept':{k:v for k,v in old.items() if k not in ['9201070','1002']},'old_bait_per_usd':oldbait/cash,'new_bait_per_usd':newbait/cash,'subtotal_roi_old':[float((oldbait*v+oldgem/500)/cash) for v in ev],'subtotal_roi_new':[float((newbait*v+newgem/500)/cash) for v in ev],'subtotal_value_change':[float((newbait*v+newgem/500)/(oldbait*v+oldgem/500)-1) for v in ev]})
 ledger={};cases={};N=2048;seed=20262046
 for key,label,cap,policy,bpmode,q in defs:
  cases[key]={'label':label,'variants':{}}
  for with_puzzle in [0,1]:
   for proposed in [0,1]:
    aa=list(args);aa[8]=args[8].copy()
    if proposed:
     aa[8][14:19]=aa[8][14:19]*BAIT_PCT//100;aa[8][22:27]=aa[8][22:27]*BAIT_PCT//100
    raw=run_daily_plan(N,seed,np.array(policy,np.int64),0,*aa,trace_player=0,budget_cents=cap,purchase_quota=q,bp_mode=bpmode,pack_coins=np.zeros(sizes,np.int64),free_coins=np.zeros(20,np.int64),graph_gates=np.array(basis['collection_gates'],np.int64),graph_coins=np.zeros(4,np.int64),target_mode=1,confirmed_bonus=1,daily_limits=dl,puzzle_enabled=with_puzzle,release_days=release,daily_package_start=22,final_daily_bait=125)
    s,days,tr,bu,bpl,u,w,events,pd,finalgift=raw;vkey=('puzzle' if with_puzzle else 'base')+('_new' if proposed else '_old');store=key+'__'+vkey+'__'
    for name,v in zip(['stats','days','trace','purchases','bp_levels','uniques','wallet','events','puzzle_daily','final_daily_gift'],raw):ledger[store+name]=v
    diamonds=bu[:,-1]@arr('diamond')
    if proposed:
     for j in list(range(14,19))+list(range(22,27)):diamonds-=bu[:,-1,j]*(cat[j]['diamond']-cat[j]['diamond']*GEM_PCT//100)
    cash=s[:,0].mean()/100;full=pd[:,-1,3];known=diamonds/500+w[:,-1]*.048+full*30
    # Excludes unchanged VIP/aid/compass/shovels; includes actual puzzle materials only once.
    cases[key]['variants'][vkey]={'cash':float(cash),'fish':float(s[:,1].mean()),'coin':float(w[:,-1].mean()),'rounds':float(s[:,6].mean()),'target_hits':float(s[:,12:15].sum(axis=1).mean()),'diamond':float(diamonds.mean()),'puzzle_cells':float(pd[:,-1,0].mean()),'puzzle_cells_quantiles':np.quantile(pd[:,-1,0],[.1,.5,.9]).tolist(),'puzzle_completion_rate':float(full.mean()),'puzzle_bait':float(pd[:,-1,2].mean()),'final_daily_bait':float(finalgift[:,-1].mean()),'known_value':float(known.mean()),'known_value_over_cash':None if not cash else float(known.mean()/cash),'daily_fish':np.cumsum(days[:,:,0],axis=1).mean(axis=0).tolist(),'daily_coin':w.mean(axis=0).tolist(),'daily_puzzle_cells':pd[:,:,0].mean(axis=0).tolist(),'daily_full_rate':pd[:,:,3].mean(axis=0).tolist(),'paid_baits':float(days[:,:,6].sum(axis=1).mean()),'first_baits':float(days[:,:,5].sum(axis=1).mean()),'purchases':bu[:,-1].mean(axis=0).tolist()}
  print('daily variants',key,flush=True)
 out={'option':'mild20' if MILD else 'strong40','bait_pct':BAIT_PCT,'gem_pct':GEM_PCT,'status':'PROPOSAL_NOT_CONFIGURED','source_commit':SOURCE,'source':source,'source_sha256':manifest,'basis_model':str(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json'),'basis_input_sha256':hashlib.sha256((ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json').read_bytes()).hexdigest(),'basis':basis,'catalog':cat,'proposal':proposal,'cases':cases,'n':N,'seed':seed,'coin_usd':.048,'basis_table4_steady_bait_usd':ev,'p2_final_bait_old_new':[125,125],'random_supply_branch_conflict':[{'sku':x['sku'],'df11_direct_bait':x['content'].get('9201070',0),'basis805_bait':basis['catalog'][19+i]['bait'],'recommendation':'本轮不改；43先核分支归并，不将0饵静默当成已有100/250/500'} for i,x in enumerate(source['fishing_direct'][5:])],'configuration_written':False}
 np.savez_compressed(OUT/'每日礼包四情景总账.npz',**ledger);(OUT/'每日礼包模型.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proposal':[(x['sku'],x['old_bait'],x['new_bait'],x['new_diamond']) for x in proposal],'cases':cases},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
