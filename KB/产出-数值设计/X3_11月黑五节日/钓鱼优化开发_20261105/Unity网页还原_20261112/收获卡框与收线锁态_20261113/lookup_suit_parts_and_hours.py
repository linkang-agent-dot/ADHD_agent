from pathlib import Path
import csv,json
root=Path('C:/x3-project/gdconfig/tsv')
def tab(n):
 r=list(csv.reader((root/n).open(encoding='utf-8-sig',newline=''),delimiter='\t'));return[dict(zip(r[5],x))for x in r[6:]if x and x[0]]
for x in tab('Item__Item.tsv'):
 if (x.get('UseEffect')=='9'and x.get('UseParameter','').split('|')[0]in['31','32','33','34','35','36'])or x.get('Name')in['1小时建造加速','1小时招募加速','1小时研究加速']:print(json.dumps({k:x.get(k)for k in ['ID','Name','UseEffect','UseParameter']},ensure_ascii=False))
for x in tab('Ship__ShipSkin.tsv'):
 if x['ID']in['33','34','35','36']:print('Skin',json.dumps({k:x.get(k)for k in ['ID','Name','UnitTroopID','DK_Icon','FxID','Quality']},ensure_ascii=False))
