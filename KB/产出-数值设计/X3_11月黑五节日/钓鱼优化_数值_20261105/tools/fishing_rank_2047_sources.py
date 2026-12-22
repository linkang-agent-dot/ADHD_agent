"""Read-only rank/skin precedent snapshot. No game/configuration writes."""
from pathlib import Path
import csv, io, json, subprocess, hashlib
from fishing_daily_clone_20261110 import tab
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'收口_20261109/排行榜_P2投放_2047'
REPO=r'C:\x3-project'
def git(*args):return subprocess.check_output(['git','-C',REPO,*args])
def main():
 OUT.mkdir(exist_ok=True); src=OUT/'sources';src.mkdir(exist_ok=True)
 refs={b:git('rev-parse','origin/'+b).decode().strip() for b in ['dev','dev_festival','dev_festival_11','qa']};rev=refs['dev_festival_11'];cache={};hashes={}
 def rows(n):
  if n not in cache:cache[n],hashes[n]=tab(rev,n)
  return cache[n]
 psrc=ROOT.parent/'第3包_20261030/_sources';p2hash={}
 def p2(no):
  p=next(psrc.glob('p2_slot_config_'+str(no)+'_*.csv'));p2hash[str(no)]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
  return list(csv.DictReader(p.open(encoding='utf-8-sig')))
 pr=json.loads((ROOT/'sources/p2/2122_fishing_rows.json').read_text('utf8'));reward=p2(2118);pit={x['A_INT_id']:x for x in p2(1111)}
 groups={x['A_INT_rank_components'] for x in pr};prewards=[x for x in reward if x['A_INT_group'] in groups];pids={str(z['asset']['id']) for x in prewards for z in json.loads(x['A_ARR_reward'])}
 pnames={i:pit[i] for i in pids};related=[x for x in pit.values() if '钓鱼' in x.get('S_STR_comment','') and ('皮肤' in x.get('S_STR_comment','') or '组件' in x.get('S_STR_comment',''))]
 items=rows('Item__Item');itemmap={x['ID']:x for x in items};ranks=rows('ActvFishingGameRank__ActvFishingGameRank');rids={x['ID'] for x in ranks}
 slots=[x for x in rows('Rank__RankRewardSlotCfg') if x['RankType'] in rids];rewardids={x['RewardID'] for x in slots};allreward=rows('Reward__Reward')
 shipids={str(i) for i in range(25,37)}|{'18'};chosen=[x for x in items if x.get('UseEffect')=='9' and x.get('UseParameter','').split('|')[0] in shipids and x.get('UseParameter','').endswith('|-1')]
 componentids={'5304311','5304312','82012','82046'}
 source={'p2_rank':pr,'p2_rewards':prewards,'p2_items':pnames,'p2_related_skins':related,'fishing_ranks':ranks,'rank_cfg':[x for x in rows('Rank__RankCfg') if x['ID'] in rids],'slots':slots,'rank_rewards':[x for x in allreward if x['RewardID'] in rewardids],'skins':[x for x in rows('Ship__ShipSkin') if x['ID'] in shipids],'suits':rows('Ship__ShipSkinSuit'),'items':chosen,'components':[itemmap[i] for i in componentids]}
 # Identify actual channels, never infer that an obtain-tip is an active reward.
 channelids={x['ID'] for x in chosen}|componentids
 cr=[x for x in allreward if x.get('ItemID') in channelids];cg={x['RewardID'] for x in cr}
 source['channel_rewards']=cr
 source['channel_rank_slots']=[x for x in rows('Rank__RankRewardSlotCfg') if x['RewardID'] in cg]
 source['channel_packs']=[x for x in rows('Pack__Pack') if x.get('Content') in cg]
 source['prices']=rows('Pack__PackPrice')
 source['component_exchange']=[x for x in rows('ActvExchange__ActvExchange') if x.get('ChangeItem') in componentids]
 box=json.loads(pit['111110360']['A_MAP_category_param'])['select_box']
 source['p2_daily_box_contents']=[pit[str(x['id'])] for x in box]
 valuefile=ROOT/'sources/per_bait/官方完整道具价值摘录.json';values=json.loads(valuefile.read_text('utf8'))
 source['official_valuation']={'path':str(valuefile),'sha256':hashlib.sha256(valuefile.read_bytes()).hexdigest(),'entries':{i:values.get(i) for i in ['1227','5304311','5304312','82012','15173','15174','15175','15176','15177']}}
 # Shared constant tables use string keys, not the normal numeric-row parser.
 raw=git('show',rev+':gdconfig/tsv/ConstConfig__ConstCfg.tsv');const=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
 source['ship_compensation_constants']=[[v for v in x if v] for x in const if any('ShipSkinReimburse' in v for v in x)]
 paths=['server/GameServer.Hotfix/PlayerMeta/Ship/ShipMeta.Skin.cs','server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Item.cs','server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.cs','server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Catch.cs','server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Lifecycle.cs','server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/Bindings.cs']
 code=[]
 for p in paths:
  raw=git('show',rev+':'+p);f=src/Path(p).name;f.write_bytes(raw);code.append({'path':p,'snapshot':str(f),'sha256':hashlib.sha256(raw).hexdigest()})
 # Candidate group ranges: references are candidates only, not reservations.
 audit=[];candidates=[]
 inventories={b:set(git('ls-tree','-r','--name-only',v,'--','gdconfig/tsv').decode().splitlines()) for b,v in refs.items()}
 for n,col,start,count in [('Rank__RankCfg','ID',9230,8),('ActvFishingGameRank__ActvFishingGameRank','ID',9230,8),('Rank__RankRewardSlotCfg','ID',1010400,9),('Reward__Reward','RewardID',82062800,4),('Reward__Reward','ID',41009900,8),('Item__Item','ID',15190,1)]:
  path='gdconfig/tsv/'+n+'.tsv'
  ss={b:({x.get(col) for x in tab(v,n)[0]} if path in inventories[b] else set()) for b,v in refs.items()}
  while any(str(i) in st for st in ss.values() for i in range(start,start+count)):start+=count
  vals=list(range(start,start+count));candidates.append({'table':n,'column':col,'values':vals,'reserved':False})
  audit.extend({'branch':b,'commit':refs[b],'table':n,'table_absent':path not in inventories[b],'column':col,'values':vals,'collision':any(str(i) in st for i in vals)} for b,st in ss.items())
 # Resolve user-facing Chinese text without emitting the giant table.
 raw=git('show',rev+':gdconfig/tsv/i18n/Text__Text.tsv');a=csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t');heads=[next(a) for _ in range(6)];keys={x['Name'] for x in source['skins']}|{x['Name'] for x in source['suits']};texts=[]
 for x in a:
  if any(z in keys for z in x[:3]):texts.append([v for v in x if v][:5])
 source['skin_texts']=texts
 d={'status':'PROPOSAL_ONLY','branches':refs,'source':source,'table_sha256':hashes,'p2_snapshot':p2hash,'code':code,'candidate_ids':candidates,'id_audit':audit,'configuration_written':False,'coin_usd':.048}
 (OUT/'排行榜来源.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps({'source_rev':rev,'p2_related_skins':[(x['A_INT_id'],x['S_STR_comment']) for x in related],'skin_texts':texts,'chosen_items':[(x['ID'],x['Name']) for x in chosen],'channels':len(cr),'candidate_ids':[(x['table'],x['values'][0],x['values'][-1]) for x in candidates],'audit_pass':not any(x['collision'] for x in audit)},ensure_ascii=False))
if __name__=='__main__':main()
