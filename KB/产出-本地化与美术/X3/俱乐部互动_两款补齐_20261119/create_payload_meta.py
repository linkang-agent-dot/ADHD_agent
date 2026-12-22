import json,uuid,re,hashlib
from pathlib import Path
R=Path(__file__).parent;P=R/'payload';rows=[]
for p in sorted(P.rglob('*')):
 if p.suffix not in ['.mp4','.png']:continue
 meta=Path(str(p)+'.meta');template=R/'source'/('RoleF1036_103602_idle_sbs.mp4.meta' if p.suffix=='.mp4' else 'RoleF1036_103602_mask.png.meta')
 if not meta.exists():
  raw=template.read_bytes();raw=re.sub(rb'(?m)^guid: [a-f0-9]+',('guid: '+uuid.uuid4().hex).encode(),raw);meta.write_bytes(raw)
 raw=meta.read_bytes();guid=re.search(rb'(?m)^guid: (\w+)',raw)[1].decode();rows.append({'path':str(p.relative_to(P)).replace('\\','/'),'guid':guid,'meta_sha256':hashlib.sha256(raw).hexdigest(),'source_template':str(template)})
assert len(set(x['guid'] for x in rows))==len(rows);(R/'payload_meta_manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print('payload meta pairs',len(rows),'unique GUIDs')
