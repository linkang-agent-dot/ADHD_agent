import json,struct
from collect_eight_game_assets import get,CACHE
rs=json.loads((CACHE/'march_original_models.json').read_text(encoding='utf-8'))
for name in ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche']:
 r=next(x for x in rs if x['model']==name)
 p=get('dark_war_survival','download','march_motion/blender/'+name+'/'+name+'.glb',parse=False,url=r['asset']['preview'])
 b=p.read_bytes(); n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]); print(name,'skins',len(d.get('skins',[])),'nodes',[(x.get('name'),x.get('skin')) for x in d.get('nodes',[])],'animations',len(d.get('animations',[])))
