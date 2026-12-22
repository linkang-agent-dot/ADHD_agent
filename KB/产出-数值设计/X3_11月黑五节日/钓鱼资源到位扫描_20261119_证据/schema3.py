from snapshot import Snapshot
import csv,io,json
s=Snapshot('df')
for n in ['ActvBattlePassScore__BattlePassScore','ActvBattlePassScore__BattlePassScoreReward','ActvTask__ActvTask','ActvExchange__ActvExchange','Dialogue__Dialogue']:
 rows=s.table(n);print(n,[k for k in rows[0] if not k.startswith('列')][:50]);print(json.dumps([{k:v for k,v in r.items() if v and not k.startswith('列')} for r in rows if any(r.get(k) in {'9203','34304','8502','1010101','1010201'} for k in ['_id','Group','GroupID','ContentID','DialogueID'])][:2],ensure_ascii=False)[:1800])
t=s.text('gdconfig/tsv/i18n/Text__Text.tsv');print('TEXT first lines', [x[:600] for x in t.splitlines()[:5]])
s.close()
