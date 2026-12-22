import json
from pathlib import Path
P=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
for name in ['original_display_components.json','main_appearance_components.json','restore_pack/manifest.json']:
 d=json.loads((P/name).read_text(encoding='utf-8'));print(name,type(d).__name__,list(d)[:12] if isinstance(d,dict) else len(d))
 if isinstance(d,list):
  print('first keys',list(d[0]));print('bundlekeys',list(d[0]['bundles'][0]));print('componentkeys',list(d[0]['bundles'][0]['components'][0]))
 else:print({k:type(v).__name__ for k,v in d.items()})
