from pathlib import Path
import csv,json
for name in ['ActvOnline__ActvOnline.tsv','Rank__RankCfg.tsv','Rank__RankRewardSlotCfg.tsv','Reward__Reward.tsv','Item__Item.tsv']:
 p=Path('C:/x3-project/gdconfig/tsv')/name
 if not p.is_file():print(name,'not present');continue
 rows=list(csv.reader(p.open(encoding='utf-8-sig',newline=''),delimiter='\t'))
 print(name)
 for i,r in enumerate(rows[:6]):print(i,json.dumps(r[:12],ensure_ascii=False))
