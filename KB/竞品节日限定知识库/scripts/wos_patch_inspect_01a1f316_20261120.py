"""Inspect actual WOS patch dictionary shape and exact ten-world membership."""
import json,re,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/WOS_01a1f316';B=Path('D:/gamelab_cache/wos/dlc_probe_01a1f316_20261120')
samples=json.loads((R/'美术资产/主城皮肤_批次_20261119/WOS/原源10款复查.json').read_text(encoding='utf-8'))['records']
results=[]
for name in ['patch_1.33.9_304_27','split_1.33.9_304_27']:
 raw=(B/name).read_bytes();value=json.loads(raw)
 result={'path':str(B/name),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'shape':type(value).__name__,'keys':list(value)[:20] if isinstance(value,dict) else None,'urls':re.findall(r'https?://[^\s"<>]+',raw.decode('utf-8'))}
 if isinstance(value,dict):
  result['field_shapes']={k:{'type':type(v).__name__,'length':len(v) if hasattr(v,'__len__') else None,'sample':str(v)[:400]} for k,v in list(value.items())[:8]}
 def walk(node,prefix=''):
  if not isinstance(node,dict):return
  for k,v in node.items():
   path=prefix+'/'+k
   if 'scene_world_building_castle_dress' in k:yield {'key':path,'value':v}
   if isinstance(v,dict):yield from walk(v,path)
 result['exact_world_entries']=list(walk(value))
 result['ten_sample_logical_matches']={r['id']:[e for e in result['exact_world_entries'] if e['key'].rsplit('/',1)[-1]==r['logical_asset'].removesuffix('.unity3d')] for r in samples}
 results.append(result)
(A/'原官方patch清单结构.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False))
