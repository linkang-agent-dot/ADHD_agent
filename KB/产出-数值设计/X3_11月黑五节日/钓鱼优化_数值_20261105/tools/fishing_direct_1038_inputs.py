"""Freeze actual default farm, source payouts and cash catalog. Never writes configuration."""
from pathlib import Path
import json,hashlib,subprocess,collections
import numpy as np
from fishing_daily_clone_20261110 import tab
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/直接鱼币重算_1038';WT=r'C:\x3p-wt-fishing-opt-20261105'
def prepare():
 OUT.mkdir(parents=True,exist_ok=True);rev=subprocess.check_output(['git','-C',WT,'rev-parse','HEAD']).decode().strip();cache={};hashes={}
 def rows(n):
  if n not in cache:cache[n],hashes[n]=tab(rev,n)
  return cache[n]
 cfg=next(x for x in rows('ActvFishingGameCfg__ActvFishingGameCfg') if x['ID']=='21219100');farm=cfg['DefaultFarmID'];fish=sorted([x for x in rows('ActvFishingGameFish__ActvFishingGameFish') if x['FarmID']==farm],key=lambda x:int(x['ID']));ix={x['ID']:i for i,x in enumerate(fish)}
 levels=sorted([x for x in rows('ActvFishingGameLevel__ActvFishingGameLevel') if x['FarmID']==farm],key=lambda x:int(x['Level']));prob=np.zeros((8,32));drops=rows('ActvFishingGameDrop__ActvFishingGameDrop')
 for i,x in enumerate(levels):
  dd=[y for y in drops if y['PoolID']==x['DropPoolID']];den=sum(int(y['Weight']) for y in dd)
  for y in dd:prob[i,ix[y['FishID']]]=int(y['Weight'])/den
 rw=collections.defaultdict(collections.Counter)
 for x in rows('Reward__Reward'):
  if x.get('ItemType')=='1':rw[x['RewardID']][x['ItemID']]+=int(x['MinNum'])
 order=rows('ActvFishingGameOrderRule__ActvFishingGameOrderRule');qweights=[[int(next(x for x in order if x['RuleKind']=='FISH_QUALITY_WEIGHT' and x['OrderQuality']==str(q))[f'FishQuality{k}Weight']) for k in range(1,5)] for q in range(1,4)];oq=[int(next(x for x in order if x['RuleKind']=='ORDER_QUALITY_WEIGHT' and x['OrderQuality']==str(q))['RandomWeight']) for q in range(1,4)]
 pack={x['ID']:x for x in rows('Pack__Pack')};price={x['Id']:int(x['Dollar']) for x in rows('Pack__PackPrice')};old=json.loads((ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json').read_text('utf8'));cat=[]
 for i,x in enumerate(old['catalog']):
  p=pack[x['sku']];content=rw.get(p.get('Content',''),{})
  if i==3:
   content=collections.Counter()
   for y in old['catalog'][:3]:content.update(rw[pack[y['sku']]['Content']])
  daily=(10 if x['sku']=='4903081' else 1) if i>=14 else 0
  cat.append(dict(x,cents=price[p['Price']],bait=content.get('9201070',0),assist=content.get('9201071',0),daily_limit=daily,limit=daily*7 if daily else 1,gate=int(levels[i-6]['ExpThreshold']) if 6<=i<14 else 20 if i==5 else 0,new_coin=0))
 model={'source_commit':rev,'source_sha256':hashes,'farm':farm,'fish':fish,'levels':levels,'prob':prob.tolist(),'points':[int(x['Point']) for x in fish],'qualities':[int(x['Quality']) for x in fish],'first_bait':[rw[x['FirstRewardID']].get('9201070',0) for x in fish],'target_fish_weights':qweights,'round_weights':oq,'hit_coin':[11,22,45],'complete_coin':[34,68,135],'catalog':cat,'day_bait':2,'coin_usd':.048,'configuration_written':False}
 (OUT/'当前底数.json').write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf8');return model
def args(d):
 a=lambda k:np.array([x[k] for x in d['catalog']],np.int64);p=np.array(d['prob']);cdf=np.cumsum(p,axis=1);cdf[:,-1]=1
 return [np.array([int(x['ExpThreshold']) for x in d['levels']],np.int64),p,cdf,np.array(d['points'],np.int64),np.array(d['qualities'],np.int64),np.array(d['first_bait'],np.int64),np.array(d['target_fish_weights'],np.int64),a('cents'),a('bait'),a('assist'),a('limit'),np.array([x['gate'] for x in d['catalog'][6:14]],np.int64)]
if __name__=='__main__':print(json.dumps({'farm':prepare()['farm']}))
