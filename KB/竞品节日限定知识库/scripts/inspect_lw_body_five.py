import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;P=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316/主体回补_5根候选_0221/manifest.json'
d=json.loads(P.read_text(encoding='utf-8-sig'));assert isinstance(d,dict) and len(d['records'])==5
print(json.dumps({'top_keys':list(d),'first_row_keys':list(d['records'][0])},ensure_ascii=False))
for r in d['records']:
 print(json.dumps({'id':r['id'],'qualified':r['qualified'],'root':r['configured_root'],'cover_duration_ms':r['cover']['duration_ms'],'cover_bytes':r['cover']['bytes'],'start':r.get('cover_excerpt_start_seconds'),'source_verified':r.get('source_snapshot_verified'),'display_warnings':r.get('display_warnings'),'native_signal':bool(r.get('original_native_empty_signal_receiver')),'scope':r['scope']},ensure_ascii=False))
