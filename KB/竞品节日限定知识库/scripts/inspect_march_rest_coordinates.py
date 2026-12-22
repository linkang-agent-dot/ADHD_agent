import json,struct
from pathlib import Path
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
b=(p/'dark_war_survival/march_motion/blender/WorldTroopSkin_Dva02/WorldTroopSkin_Dva02.glb').read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);sk=d['skins'][0]
print('skin',sk)
for i in sk['joints']:print(i,d['nodes'][i])
rs=json.loads((p/'march_original_motion_dependencies.json').read_text(encoding='utf-8'));q=next(x for x in rs if x['fileid']==53)
a=next(x['data'] for x in q['objects'] if x['type']=='Avatar');print('avatar keys',list(a['m_Avatar']));print('avatar skeleton',str(a['m_Avatar'].get('m_AvatarSkeleton'))[:2200]);print('pose',str(a['m_Avatar'].get('m_AvatarSkeletonPose'))[:2500])
