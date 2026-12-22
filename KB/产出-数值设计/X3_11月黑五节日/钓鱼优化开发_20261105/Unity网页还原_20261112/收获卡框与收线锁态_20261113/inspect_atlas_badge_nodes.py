from pathlib import Path
import json
case=Path(__file__).parent;d=json.loads((case/'runtime-v6/atlas_overview_scene.json').read_text(encoding='utf-8'))
for r in d:
 if r.get('sprite') and any(t in r.get('sprite','').lower()for t in ['btn','button','quality','label','orange']):print(json.dumps(r,ensure_ascii=False))
for r in d:
 if r.get('text')in ['28/32','1 / 4','普通']:print(json.dumps(r,ensure_ascii=False))
