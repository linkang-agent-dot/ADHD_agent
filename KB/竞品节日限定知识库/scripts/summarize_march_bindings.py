import json
from pathlib import Path
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
d=json.loads((p/'march_prefab_original_components.json').read_text(encoding='utf-8'))
print('externals',len(d['externals']))
for n,x in enumerate(d['externals'],1):print(n,x)
for m in d['models']:
 print('\nMODEL',m['name'],m['key'],len(m['objects']))
 for o in m['objects']:
  for c in o.get('motion_components',[]):
   if c['type'] not in ['Animator','Animation']:continue
   v=c['data'];print(o['name'],c['type'],{k:v.get(k) for k in ['m_Controller','m_Avatar','m_Animation','m_Animations','m_PlayAutomatically']})
