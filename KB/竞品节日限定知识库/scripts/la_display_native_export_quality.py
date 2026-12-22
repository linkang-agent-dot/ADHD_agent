from la_display_fetch import fetch,ROOT
from pathlib import Path
import json
for file in (ROOT/'model_details').glob('*.json'):
 if file.name.endswith('.receipt.json'):continue
 d=json.loads(file.read_text(encoding='utf-8'));name=Path(d['main']).stem
 for f in d['files']:
  if f['path'] not in ['Unity/unity_source.json','Unity/unity_verification.json'] and not (f['path'].startswith('Unity/Prefab/') and f['path'].endswith('.prefab')):continue
  p=fetch('download','model_unity/'+name+'/'+f['path'],parse=False,url=f['url']);text=p.read_text(encoding='utf-8');print(name,f['path'],text[:2200])
