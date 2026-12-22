import json
from snapshot import Snapshot,ROOT
s=Snapshot('df')
for n in ['ActvBattlePassScore__BattlePassScore','ActvBattlePassScore__BattlePassScoreReward','ActvTask__ActvTask','ActvExchange__ActvExchange','Dialogue__Dialogue','Personalize__PersonalizeAvatarFrameCfg','PlayerTitle__PlayerTitle','i18n/Text__Text']:
 rows=s.table(n);print(n,len(rows),list(rows[0]) if rows else [])
 seeds={'9203','34304','8502','331','332','333','1010101','1010201'}
 print(json.dumps([r for r in rows if any(r.get(k) in seeds for k in ['_id','Group','GroupID','ContentID','DialogueID'])][:2],ensure_ascii=False)[:2300])
print('CSTable', [p for p in s.tree if 'FishingGame' in p and p.endswith(('.cs','.prefab'))])
s.close()
