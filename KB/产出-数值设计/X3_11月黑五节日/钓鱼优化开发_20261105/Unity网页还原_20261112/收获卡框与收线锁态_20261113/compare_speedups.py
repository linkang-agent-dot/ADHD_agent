from pathlib import Path
import csv,json
case=Path(__file__).parent
root=Path('C:/x3-project/gdconfig/tsv')
def tab(root,n):
 r=list(csv.reader((root/n).open(encoding='utf-8-sig',newline=''),delimiter='\t'));return[dict(zip(r[5],x))for x in r[6:]if x and x[0]]
slots=tab(root,'Rank__RankRewardSlotCfg.tsv');rewards=tab(root,'Reward__Reward.tsv');items={r['ID']:r for r in tab(root,'Item__Item.tsv')}
res=[]
for rid in ['2085','2099','2086']:
 for sl in [s for s in slots if s['RankType']==rid]:
  lines=[]
  for r in rewards:
   if r['RewardID']!=sl['RewardID']:continue
   it=items.get(r['ItemID'],{})
   if it.get('Type')=='5':lines.append({'row':r['ID'],'item':r['ItemID'],'name':it['Name'],'num':r['MinNum'],'seconds_each':it['UseParameter']})
  res.append({'rank':rid,'range':[sl['RankSlotBegin'],sl['RankSlotEnd']],'group':sl['RewardID'],'speedups':lines})
(case/'rank-speedup-comparison.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
for rid in ['2085','2099','2086']:print(rid,json.dumps([r for r in res if r['rank']==rid][:5],ensure_ascii=False))
wt=Path('E:/x3p-wt-fishing-review-fixes-20261113/gdconfig/tsv');wr=tab(wt,'Reward__Reward.tsv')
print('WT top1',json.dumps([{k:r[k]for k in ['ID','ItemID','MinNum']}for r in wr if r['RewardID']=='82062182'],ensure_ascii=False))
