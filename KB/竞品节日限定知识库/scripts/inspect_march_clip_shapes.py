import json
from pathlib import Path
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
a=json.loads((p/'dark_war_survival/march_motion/animation/index.json').read_text(encoding='utf-8'))
print('index shape',type(a).__name__,list(a)[:8] if isinstance(a,dict) else len(a))
rs=a.get('items',a.get('assets',[])) if isinstance(a,dict) else a
for r in rs:
 if any(s in json.dumps(r).lower() for s in ['jingche','dva','dve','purpleboss','huochetou','xingjungou']):print(json.dumps(r,ensure_ascii=False)[:1500])
d=json.loads((p/'march_original_motion_dependencies.json').read_text(encoding='utf-8'))
for b in d:
 print('\nFILE',b['fileid'],b['path'])
 for o in b['objects']:
  if o['type']=='AnimationClip' and ('walk' in o['data']['m_Name'] or b['fileid']==53):
   t=o['data'];print('CLIP',o['id'],t['m_Name'],list(t))
   print('muscleclip',str(t.get('m_MuscleClip'))[:1800]);print('binding',str(t.get('m_ClipBindingConstant'))[:1300]);break
