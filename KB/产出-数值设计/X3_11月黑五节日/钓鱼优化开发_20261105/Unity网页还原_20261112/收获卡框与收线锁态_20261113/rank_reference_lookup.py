from pathlib import Path
import csv,json
root=Path('C:/x3-project/gdconfig/tsv')
for name,ids in [('ActvOnline__ActvOnline.tsv',{'10072106','108502'}),('Rank__RankCfg.tsv',{'2086'}),('ActvDigKeys__ActvDigKeys.tsv',set())]:
 rows=list(csv.reader((root/name).open(encoding='utf-8-sig',newline=''),delimiter='\t'))
 print(name,'header',json.dumps(rows[3],ensure_ascii=False))
 if ids:
  for r in rows[4:]:
   if r and r[0]in ids:print(json.dumps(dict(zip(rows[3],r)),ensure_ascii=False))
