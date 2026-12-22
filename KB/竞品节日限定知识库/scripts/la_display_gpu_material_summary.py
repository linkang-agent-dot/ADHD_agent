import json
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117')
d=json.loads((P/'platform_probe_raw.json').read_text(encoding='utf-8'));s={(r['cab'],r['pathId']):r for r in d['shaders']}
print('shader_count',len(d['shaders']),'platform_sets',sorted(set(tuple(p['id'] for p in x['platforms']) for x in d['shaders'])))
for mat in d['materials']:
 name=mat['name'] or ''
 if any(v in name for v in ['guiyixiaowu','shuishanghuati','huanxiangzhicheng','haidaochuan','Build_Skin','build_skin']):
  key=tuple(mat['shader_key']) if mat['shader_key'] else None;sh=s.get(key,{});print('MAT',name,'shader',sh.get('name'),'keywords',mat['keywords'],'props',mat['savedProperties'])
for sh in d['shaders']:
 if sh['name']=='Unlit/Texture-Shadow-Outline-GPUInstancing':
  print('SHADER_PROPS',sh['properties']);print('OFFSETS',sh['offsets'],'CLENS',sh['compressedLengths'],'DLENS',sh['decompressedLengths']);break
