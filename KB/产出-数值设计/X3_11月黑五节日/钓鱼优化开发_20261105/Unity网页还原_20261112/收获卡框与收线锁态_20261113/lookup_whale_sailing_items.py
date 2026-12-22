from pathlib import Path
import csv,json
p=Path('C:/x3-project/gdconfig/tsv/Item__Item.tsv');r=list(csv.reader(p.open(encoding='utf-8-sig',newline=''),delimiter='\t'));rows=[dict(zip(r[5],x))for x in r[6:]if x and x[0]]
for it in rows:
 n=it.get('Name','')
 if ('鲸' in n and ('永久'in n or'至尊'in n))or('至尊'in n and('航行'in n or'特效'in n)):
  print(json.dumps({k:it.get(k)for k in ['ID','Name','UseEffect','UseParameter','DisplayKey','Icon']},ensure_ascii=False))
