"""Find a positive-evidence next march batch; read-only on the shared gallery."""
import json,csv,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\puzzles_and_survival')
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'];rows=[r for r in records if r.get('project')=='puzzles_and_survival' and r.get('kind')=='行军外观'];print('ROWS',len(rows),json.dumps([{k:r.get(k) for k in ['key','name','skin_id','resource_keys','is_default']} for r in rows[:15]],ensure_ascii=False))
images=json.loads((B/'art_index/images.json').read_text(encoding='utf-8'));print('IMAGES_SHAPE',type(images).__name__,len(images))
assert isinstance(images,list)
matches=[r for r in images if re.search(r'army(?:32|33|34)_walk_',r.get('name',''))]
print('SPRITES_FOUND',len(matches),json.dumps(matches[:3],ensure_ascii=False)[:5000])
lua=(B/'march_motion/lua/mapconfig.lua').read_text(encoding='utf-8')
p=Path(r'D:\gamelab_cache\ui_review_20261117\pns_containers.json')
if p.is_file():
 d=json.loads(p.read_text(encoding='utf-8'));print('CONTAINERS_SHAPE',type(d).__name__)
 if isinstance(d,dict):
  print('CONTAINER_KEYS',list(d)[:6]);print('CONTAINER_SAMPLE',json.dumps(next(iter(d.items())),ensure_ascii=False)[:1600])
  matches=[]
  for k,value in d.items():
   if isinstance(value,list):
    matches.extend({'bundle':k,'asset':v} for v in value if any(x in str(v).lower() for x in ['army32','army33','army34','army35','army36','army40']))
   elif isinstance(value,dict):
    matches.extend({'bundle':k,'asset':vk,'value':vv} for vk,vv in value.items() if any(x in str(vk).lower() for x in ['army32','army33','army34','army35','army36','army40']))
  print('CONTAINER_MATCHES',len(matches),json.dumps(matches[:12],ensure_ascii=False)[:6000])
  found=[k for k in d if any(n in k for n in ['army','march'])];print('ARMY_KEYS',len(found),json.dumps(found[:70],ensure_ascii=False))
  print('WORLD_ATLAS_KEYS',json.dumps([k for k in d if 'worldmap' in k and any(n in k for n in ['.spriteatlas','.png'])][:20],ensure_ascii=False))
