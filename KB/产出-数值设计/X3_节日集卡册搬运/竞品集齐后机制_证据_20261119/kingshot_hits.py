import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
en={};cn={}
for p in (ROOT/'kinshot/selected').glob('*.json'):
    ob=json.loads(p.read_text(encoding='utf-8'));print(p.name,type(ob).__name__,len(ob))
    if not isinstance(ob,dict):continue
    (cn if 'zh_cn' in p.name else en).update(ob)
hits=[]
for k in en.keys()|cn.keys():
    s=str(k)+' '+str(en.get(k,''))+' '+str(cn.get(k,''))
    if re.search(r'album|卡册|集卡|收藏册|集齐|集满|图鉴',s,re.I):hits.append({'key':k,'en':en.get(k),'cn':cn.get(k)})
(ROOT/'kinshot/album_hits.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8')
print('KShits',len(hits))
for r in hits:
    s=str(r)
    if re.search(r'reset|重置|再次|轮|complete|reward|奖励',s,re.I): print(json.dumps(r,ensure_ascii=False)[:1600])
p=ROOT/'State_of_Survival/selected/souvenircardmodule.lua';lines=p.read_text(encoding='utf-8').splitlines()
for i in range(507,528): print(str(i+1)+':'+lines[i])
for name in ['souvenir_card_sub_series_101_rarity_1','souvenir_card_sub_series_101_rarity_2','souvenir_card_sub_series_101_rarity_3']:
    import csv
    rows=csv.DictReader((ROOT/'State_of_Survival/selected/souvenir_card_collection.csv').open(encoding='utf-8-sig'))
    print(next(r for r in rows if r['Id']==name))
