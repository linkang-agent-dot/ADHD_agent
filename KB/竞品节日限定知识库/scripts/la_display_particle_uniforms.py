import json,re
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117');d=json.loads((P/'glsl_and_matrix_evidence.json').read_text(encoding='utf-8'));raw=json.loads((P/'platform_probe_raw.json').read_text(encoding='utf-8'))
for sh in d['shaders']:
 if not sh['name'].startswith('IH/'):continue
 a=next(r for r in raw['shaders'] if r['name']==sh['name']);props=[r['m_Name'] for r in a['properties']['m_Props']];text=Path(sh['path']).read_text(encoding='utf-8');decls=sorted(set(re.findall(r'(?:float|vec[234]|int|uint|sampler2D|samplerCube|mat4)\s+(_[A-Za-z0-9_]+)(?:\s*\[|\s*;)',text)));print(sh['name'],'uniforms',sh['uniforms'],'undeclaredAsProperty',[x for x in decls if x not in props],'props',props)
