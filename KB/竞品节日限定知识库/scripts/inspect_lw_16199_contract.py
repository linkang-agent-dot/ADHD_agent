"""Print small contract fields and verify native guard/source audit paths."""
import json
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;P=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316/最终报审_38ID_0205/manifest.json'
d=json.loads(P.read_text(encoding='utf-8'));r=next(r for r in d['records'] if r['id']=='16199')
print(json.dumps({k:r.get(k) for k in ['name','leader_body_verdict','leader_body_authority','leader_cover_verdict','leader_accepted_caveat','cover_selection_reason','retake_render_scope','scope','display_warnings']},ensure_ascii=False))
for field in ['native_component_evidence','native_guard_build_evidence']:
 p=Path(r[field]);assert p.is_file(),p;raw=json.loads(p.read_text(encoding='utf-8-sig'))
 print(json.dumps({'field':field,'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size,'keys':list(raw) if isinstance(raw,dict) else 'list'},ensure_ascii=False))
