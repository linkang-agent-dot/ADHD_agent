from pathlib import Path
import csv,json
root=Path('C:/x3-project/gdconfig/tsv')
for name in ['Ship__ShipSkinSuit.tsv','Ship__ShipSkin.tsv']:
 r=list(csv.reader((root/name).open(encoding='utf-8-sig',newline=''),delimiter='\t'));h=r[5];print(name,'header',json.dumps(h,ensure_ascii=False))
 rows=[dict(zip(h,x))for x in r[6:]if x and x[0]]
 if 'Suit'in name:
  for row in rows:
   if row.get('FinalSkinID')=='32':print(json.dumps(row,ensure_ascii=False))
 else:
  for row in rows:
   if row.get('ID')in['31','32']:print(json.dumps(row,ensure_ascii=False))
