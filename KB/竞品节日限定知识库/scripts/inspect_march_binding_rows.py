import csv,json
from pathlib import Path
cache=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
with (cache/'dark_war_survival/tables/decoration.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
print('DW fields',list(rows[0]))
for r in rows:
    if r.get('id') in ['40000','40002','40016','49900']:print(json.dumps(r,ensure_ascii=False))
p=Path(r'D:\gamelab_cache\ui_review_20261117\pns_containers.json');data=json.loads(p.read_text(encoding='utf-8'))
print('containers',type(data).__name__)
for k,v in data.items():
    if any(s in k.lower() for s in ['armysprite','worldmapbasesprite','mapconfig','worldmap.prefab','army.png']) or ('worldmap' in k.lower() and k.lower().endswith('.prefab') and any(s in k.lower() for s in ['army','line','sprite'])):
        print(json.dumps({'container':k,'entry':v},ensure_ascii=False)[:1500])
images=json.loads((cache/'puzzles_and_survival/art_index/images.json').read_text(encoding='utf-8'))
for prefix in ['army32','army33','army34','army35','bubing1_walk']:
    found=[r for r in images if str(r.get('name','')).lower().startswith(prefix)]
    print(json.dumps({'image_prefix':prefix,'count':len(found),'samples':found[:1]},ensure_ascii=False)[:2000])
