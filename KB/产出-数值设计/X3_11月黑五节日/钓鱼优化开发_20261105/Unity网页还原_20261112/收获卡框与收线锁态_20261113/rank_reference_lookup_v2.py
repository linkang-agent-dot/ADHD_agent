from pathlib import Path
import csv,json
root=Path('C:/x3-project/gdconfig/tsv')
def table(name):
 r=list(csv.reader((root/name).open(encoding='utf-8-sig',newline=''),delimiter='\t'));return [dict(zip(r[5],x))for x in r[6:]if x and x[0]]
ao=table('ActvOnline__ActvOnline.tsv');ranks=table('Rank__RankCfg.tsv');slots=table('Rank__RankRewardSlotCfg.tsv');rewards=table('Reward__Reward.tsv');items={r['ID']:r for r in table('Item__Item.tsv')}
act=[r for r in ao if r['ID']in ['10072106','108502']]
for r in act:print('AO',json.dumps({k:r.get(k)for k in ['ID','ActvName','ActvType','ContentID','RankID','MainRankID']},ensure_ascii=False))
rankids={'2086'}
for r in act:
 rankids.update(v.strip() for v in (r.get('RankID','')+'|'+r.get('MainRankID','')).split('|')if v.strip())
result=[]
for rid in sorted(rankids):
 rr=next((x for x in ranks if x['ID']==rid),{})
 rs=[x for x in slots if x['RankType']==rid]
 out={'rank':rr,'slots':[]}
 for sl in rs:
  lines=[x for x in rewards if x['RewardID']==sl['RewardID']]
  slout=dict(sl,rewards=[{k:x.get(k)for k in ['ID','ItemID','MinNum','MaxNum']}for x in lines])
  for line in slout['rewards']:
   it=items.get(line['ItemID'],{});line['item']={k:it.get(k)for k in ['Name','Type','SubType','UseEffect','UseParameter','DKIcon']}
  out['slots'].append(slout)
 result.append(out)
p=Path(__file__).with_name('rank-fishing-vs-dig-before.json');p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for r in result:
 print('RANK',r['rank'].get('ID'),'first2',json.dumps(r['slots'][:2],ensure_ascii=False))
