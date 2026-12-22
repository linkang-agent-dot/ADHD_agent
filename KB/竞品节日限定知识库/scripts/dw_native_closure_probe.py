import json
from pathlib import Path
P=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\original_index')
meta=json.loads((P/'bundles_meta.json').read_text(encoding='utf-8'));cab=json.loads((P/'cab_to_bundle.json').read_text(encoding='utf-8'));b=cab['cab-0d04e6ab4f2293422c8034cfcf17d302'];queue=[b];seen=set()
while queue:
 x=queue.pop()
 if x in seen:continue
 seen.add(x);queue.extend(v for v in meta[x].get('deps_bundle',[]) if v in meta)
print('closure',len(seen),'bytes',sum(meta[x].get('size',0) for x in seen));cs=json.loads((P/'containers.json').read_text(encoding='utf-8'));matches=[(k,v) for k,v in cs.items() if any(w in k for w in ['worldtroopskin_dva02.prefab','worldtroopskin_jingche.prefab'])];print('roots',matches)
