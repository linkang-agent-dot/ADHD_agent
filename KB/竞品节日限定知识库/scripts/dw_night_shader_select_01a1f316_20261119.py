"""Bind source material keyword sets to original native GLES subprogram indices."""
import json,hashlib
from pathlib import Path
D=Path(r'D:\gamelab_cache\dw_night_01a1f316_20261119')
d=json.loads((D/'remaining_meshes_prepared.json').read_text(encoding='utf-8'));rows=[]
for key,m in d['materials'].items():
 s=d['shaders'][m['shader_key']];keywords=set(m['data']['m_ValidKeywords']);matches=[]
 for p in s['native_keyword_programs']:
  if set(p['keywords'] or [])|set(p['local_keywords'] or []) != keywords:continue
  if p.get('path'):
   matches.append(p);continue
  files=[g for g in s['programs'] if g['sha256']==p['glsl_sha256']]
  for f in files:matches.append({**p,'path':f['path']})
 props=m['data']['m_SavedProperties']
 rows.append({'key':key,'name':m['data']['m_Name'],'shader':s['name'],'keywords':sorted(keywords),'matching_programs':matches,'floats':dict(props['m_Floats']),'colors':dict(props['m_Colors']),'textures':m['textures']})
(D/'selected_material_programs.json').write_text(json.dumps({'materials':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'rows':[{'name':r['name'],'shader':r['shader'],'keywords':r['keywords'],'matches':[{'native_index':m['native_index'],'path':m['path']} for m in r['matching_programs']],'nonzero_floats':{k:v for k,v in r['floats'].items() if v!=0}} for r in rows]},ensure_ascii=False)[:11000])
