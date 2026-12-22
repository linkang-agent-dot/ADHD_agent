import json
from pathlib import Path
p=Path(r'D:\gamelab_cache\la_display_chain_20261117')
r=json.loads((p/'timeline_graphs.json').read_text(encoding='utf-8'))
for x in r:
 print('\nSKIN',x['assetPath'])
 root=x['graph'][0]['data'];print('ROOT',root)
 for y in x['graph'][1:]:
  d=y.get('data',{})
  if 'm_Clips' in d:print('TRACK',y['name'],'clips',d['m_Clips'])
  if y.get('name')=='ControlPlayableAsset':print('CONTROL_EXAMPLE',d);break
