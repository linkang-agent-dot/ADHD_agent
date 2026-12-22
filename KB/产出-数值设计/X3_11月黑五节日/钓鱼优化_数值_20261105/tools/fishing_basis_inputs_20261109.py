"""Frozen inputs from the delivered basis and its git80583a2 source; read-only repositories."""
from pathlib import Path
import csv,io,json,subprocess,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'基础收益表_20261109';OUT=ROOT/'收口_20261109/基础表统一重算_1846'
SHA='80583a252f8054c89636c6c529ddefee6afad839';WT=r'C:\x3p-wt-fishing-opt-20261105'

def prepare():
 OUT.mkdir(exist_ok=True);manifest={}
 def tab(name):
  raw=subprocess.check_output(['git','-C',WT,'show',SHA+':gdconfig/tsv/'+name+'.tsv']);manifest[name]=hashlib.sha256(raw).hexdigest()
  a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
  return [{k:v for k,v in zip(a[5],x) if k and not k.startswith('列') and v} for x in a[6:] if x and x[0].isdigit()]
 fs=sorted([x for x in tab('ActvFishingGameFish__ActvFishingGameFish') if x['FarmID']=='21760001'],key=lambda x:int(x['ID']));index={f['ID']:i for i,f in enumerate(fs)}
 lv=sorted([x for x in tab('ActvFishingGameLevel__ActvFishingGameLevel') if x['FarmID']=='21760001'],key=lambda x:int(x['Level']))
 rw=tab('Reward__Reward');groups={}
 for x in rw:groups.setdefault(x['RewardID'],[]).append(x)
 def content(rid):
  d={}
  for x in groups.get(rid,[]):
   if x.get('ItemType')=='1':d[x['ItemID']]=d.get(x['ItemID'],0)+int(x['MinNum'])
  return d
 prob=np.zeros((8,32));drops=tab('ActvFishingGameDrop__ActvFishingGameDrop')
 for i,l in enumerate(lv):
  rows=[x for x in drops if x['PoolID']==l['DropPoolID']];den=sum(int(x['Weight']) for x in rows)
  for x in rows:prob[i,index[x['FishID']]]=int(x['Weight'])/den
  l['pool_weight']=den;l['threshold']=int(l['ExpThreshold'])
 order=tab('ActvFishingGameOrderRule__ActvFishingGameOrderRule');qweights=np.array([[int(next(x for x in order if x['RuleKind']=='FISH_QUALITY_WEIGHT' and x['OrderQuality']==str(j))['FishQuality'+str(q)+'Weight']) for q in [1,2,3,4]] for j in [1,2,3]],np.int64)
 hitcur=[sum(z['count'] for z in json.loads(next(x for x in order if x['RuleKind']=='TARGET_HIT_REWARD' and x['OrderQuality']==str(q))['RewardOutcomeJson'])) for q in [1,2,3,4]]
 completecur=sum(z['count'] for z in json.loads(next(x for x in order if x['RuleKind']=='TARGET_COMPLETE_REWARD')['RewardOutcomeJson']))
 pack={x['ID']:x for x in tab('Pack__Pack')};prices={x['Id']:int(x['Dollar']) for x in tab('Pack__PackPrice')}
 ids=['4903086','4903087','4903088','4903089','4903085','4903076']+[str(i) for i in range(4903063,4903071)]+[str(i) for i in range(4903077,4903085)]
 names=['×5鱼竿','×10鱼竿升级','最高鱼竿升级','一键全购鱼竿','钓鱼BP','存钱罐']+['Lv'+str(i)+'成就包' for i in range(1,9)]+['鱼饵补给'+str(i) for i in range(1,9)]
 cat=[]
 for i,pid in enumerate(ids):
  row=pack[pid];c=content(row.get('Content',''))
  if i==3:
   c={}
   for rid in ids[:3]:
    for k,v in content(pack[rid]['Content']).items():c[k]=c.get(k,0)+v
  daily=(1 if pid!='4903081' else 10) if i>=14 else 0
  cat.append(dict(sku=pid,name=names[i],cents=prices[row['Price']],bait=c.get('9201070',0),assist=c.get('9201071',0),diamond=c.get('1002',0),limit=daily*7 if daily else 1,daily_limit=daily,gate=int(lv[i-6]['ExpThreshold']) if 6<=i<14 else 20 if i==5 else 0,new_coin=0))
 bp=next(x for x in tab('ActvBattlePassScore__BattlePassScore') if x['ID']=='9203');br=sorted([x for x in tab('ActvBattlePassScore__BattlePassScoreReward') if x['Group']==bp['RewardGroup']],key=lambda x:int(x['Level']))
 bpfree=[content(x.get('FreeReward','')).get('9201070',0) for x in br];bppaid=[content(x.get('SuperReward','')).get('9201070',0) for x in br];bpaid=[content(x.get('SuperReward','')).get('9201071',0) for x in br]
 cat[4]['bait']=sum(bppaid);cat[4]['assist']=sum(bpaid)
 first=[content(x['FirstRewardID']).get('9201070',0) for x in fs]
 tasks=[x for x in tab('ActvTask__ActvTask') if x.get('ContentID')=='34304']
 dayxp=sum(content(x['Reward']).get('9201125',0) for x in tasks if x['TaskType']!='440');daybait=sum(content(x['Reward']).get('9201070',0) for x in tasks)
 assert sum(first)==196 and sum(bpfree)==50 and sum(bppaid)==275 and dayxp==290 and daybait==2
 bpprice=cat[4]['cents'];assert bpprice==999
 points=[int(f['Point']) for f in fs]
 # This assertion binds the authoritative probability inputs; the published EV is copied, not re-estimated.
 assert abs(float(prob[-1]@np.array(points))-3.125)<1e-12
 half=json.loads((ROOT/'收口_20261109/三目标大奖分配_1718/50_50版.json').read_text(encoding='utf-8'))
 out={'basis_readme':str(BASE/'README.md'),'basis_html':str(BASE/'钓鱼基础收益表_单文件.html'),'basis_sha256':{str(BASE/f):hashlib.sha256((BASE/f).read_bytes()).hexdigest() for f in ['README.md','钓鱼基础收益表_单文件.html','data/steady.json','data/newplayer.json','data/perlevel.json']},'source_commit':SHA,'tsv_object_sha256':manifest,'farm':'21760001','levels':lv,'fish':[{**x,'display_name':x['Name']} for x in fs],'prob':prob.tolist(),'points':points,'qualities':[int(x['Quality']) for x in fs],'first_bait':first,'qweights':qweights.tolist(),'current_hit_by_fish_quality':hitcur,'current_complete':completecur,'catalog':cat,'bpfree':bpfree,'bppaid':bppaid,'bpaid':bpaid,'bp_free_coin':[0]*20,'collection_gates':[20,22,24,28],'collection_coin':[0]*4,'day_nonfish_xp':dayxp,'day_bait':daybait,'half':half,'coin_usd':.048,'all_added_coin_zero':True,'source_note':'表4/5及其返还率直接引用交付README；本输入只冻结同源配置供后续路径模拟，不修改基础表。成就8包和每日限购来自基础表5＋80583a2 Bindings.cs。'}
 (OUT/'基础表输入.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');return out

def inputs():
 d=json.loads((OUT/'基础表输入.json').read_text(encoding='utf-8'));cat=d['catalog'];arr=lambda k:np.array([z[k] for z in cat],np.int64);prob=np.array(d['prob']);cdf=np.cumsum(prob,axis=1);cdf[:,-1]=1
 args=(np.array([z['threshold'] for z in d['levels']],np.int64),prob,cdf,np.array(d['points'],np.int64),np.array(d['qualities'],np.int64),np.array(d['first_bait'],np.int64),np.array(d['qweights'],np.int64),arr('cents'),arr('bait'),arr('assist'),arr('limit'),np.array([z['gate'] for z in cat[6:14]],np.int64),np.array(d['bpfree'],np.int64),np.array(d['bppaid'],np.int64),np.array(d['bpaid'],np.int64))
 return d,args
if __name__=='__main__':
 d=prepare();print(json.dumps({'fish':len(d['fish']),'packs':len(d['catalog']),'basis':d['basis_readme'],'bp_bait':sum(d['bppaid']),'first_bait':sum(d['first_bait'])},ensure_ascii=False))
