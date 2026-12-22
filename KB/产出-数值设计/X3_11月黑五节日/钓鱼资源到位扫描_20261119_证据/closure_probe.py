import json,re
from snapshot import ROOT,Snapshot
j=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'))
print('NONSTANDARD ITEMS')
for r in j['selected_tables']['Item__Item'].values():
 if r.get('UseEffect') not in ['',None,'0','1','2','3']:print({k:r.get(k) for k in ['ID','Name','UseEffect','UseParameter','DK_Icon']})
print('RANK REWARDS',len(j['selected_tables']['Rank__RankRewardSlotCfg']),len(j['selected_tables']['Rank__RankCfg']))
s=Snapshot('df')
print('ACHIEVE', [{k:v for k,v in r.items() if v and not k.startswith('列')} for r in s.table('Pack__AchievePack') if '钓鱼' in str(r)][:4])
print('SHIPTABLES',[p for p in s.tree if p.startswith('gdconfig/tsv/') and any(x in p for x in ['ShipSkin','ShipSuit','Suit__','ItemEffect'])])
p='client/Assets/Res/Audio/HeroClubQte/102004/RoleF1020_102004_interact_whisper_qte.json';t=s.text(p);print('QTE',t[:2300])
s.close()
