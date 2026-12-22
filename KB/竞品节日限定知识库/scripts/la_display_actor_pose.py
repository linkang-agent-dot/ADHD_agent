import json
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117')
d=json.loads((P/'selected_prefab_hierarchies.json').read_text(encoding='utf-8'))
for skin in d:
 print('\nASSET',skin['assetPath'])
 for var in skin['variants']:
  print('CONTEXT',var['context'])
  for n in var['nodes']:
   if any(c['type'] in ['Animator','PlayableDirector','SkinnedMeshRenderer'] for c in n['components']):print(json.dumps(n,ensure_ascii=False)[:2200])
