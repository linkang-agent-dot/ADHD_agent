from pathlib import Path
import csv,json
p=Path('C:/x3-project/gdconfig/tsv/i18n/Text__Text.tsv')
for r in csv.reader(p.open(encoding='utf-8-sig',newline=''),delimiter='\t'):
 if len(r)>3 and ('至尊'in r[3]and('航行'in r[3]or'特效'in r[3])):print(json.dumps({'key':r[0],'zh':r[3]},ensure_ascii=False))
p=Path('C:/x3-project/gdconfig/tsv/Ship__ShipSkinSuit.tsv');r=list(csv.reader(p.open(encoding='utf-8-sig',newline=''),delimiter='\t'))
for row in r[6:]:
 if row and row[0]:print(json.dumps(dict(zip(r[5][:5],row[:5])),ensure_ascii=False))
