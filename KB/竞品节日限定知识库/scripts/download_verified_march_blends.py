import json
from collect_eight_game_assets import get,CACHE
rs=json.loads((CACHE/'march_original_models.json').read_text(encoding='utf-8'))
for name in ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']:
 r=next(x for x in rs if x['model']==name)
 for f in r['files']['files']:
  if f['path'].endswith('.blend') or f['path'].startswith('textures/'):
   p=get('dark_war_survival','download','march_motion/blender/'+name+'/'+f['path'],parse=False,url=f['url'])
   print(name,f['path'],p.stat().st_size,flush=True)
