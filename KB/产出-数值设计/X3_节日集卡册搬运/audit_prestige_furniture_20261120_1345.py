import csv
import io
import json
from pathlib import Path
root=Path(__file__).parent;out=root/'续册开发_20261120/定案_1345';out.mkdir(exist_ok=True)
work=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
def table(name):
    rows=list(csv.reader(io.StringIO((work/'gdconfig/tsv'/name).read_text(encoding='utf-8')),delimiter='\t'))
    return rows[:6],[dict(zip(rows[5],row)) for row in rows[6:] if row and row[0]]
data={}
for name in ['FurnitureDecorate__FurnitureDecorate.tsv','FurnitureDecorate__FurnitureLv.tsv','FurnitureDecorate__FurnitureDecorateSkin.tsv']:
    heads,rows=table(name);data[name]={'header':heads[5],'rows':rows}
    print(name,'fields=',heads[5],'rows=',len(rows))
items=table('Item__Item.tsv')[1]
furniture_ids={str(next(iter(row.values()))) for row in data['FurnitureDecorate__FurnitureDecorate.tsv']['rows']}
selected=[]
for row in items:
    p=row.get('UseParameter','')
    try:params=json.loads(p or '[]')
    except json.JSONDecodeError:continue
    if isinstance(params,list) and params and str(params[0]) in furniture_ids:
        selected.append(row)
print('Item fields=',list(items[0]),'possible furniture-linked items=',len(selected))
data['items']=selected
(out/'家具配置全量_只读.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for row in data['FurnitureDecorate__FurnitureDecorate.tsv']['rows']:
    if any(k in json.dumps(row,ensure_ascii=False) for k in ['圣诞','感恩','黑五','秋','冬','15111','21035']):
        print(json.dumps(row,ensure_ascii=False)[:1100])
