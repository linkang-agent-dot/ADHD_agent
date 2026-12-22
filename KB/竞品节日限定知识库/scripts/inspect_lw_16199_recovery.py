"""Inspect only root and first-level manifests, never recursive frame caches."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;P=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
for p in [P/'manifest.json',*P.glob('*/manifest.json')]:
 d=json.loads(p.read_text(encoding='utf-8-sig'))
 rows=d.get('records',[]) if isinstance(d,dict) else d
 if not isinstance(rows,list):continue
 hit=[r for r in rows if isinstance(r,dict) and (r.get('key')=='last_war-skin-16199' or str(r.get('id'))=='16199')]
 if not hit:continue
 r=hit[0];print(json.dumps({'path':str(p),'records':len(rows),'top_keys':list(d)[:9] if isinstance(d,dict) else [],'row_keys':list(r),'qualified':r.get('qualified'),'root':r.get('configured_root'),'cover':r.get('cover'),'details':r.get('details'),'scope':r.get('scope')},ensure_ascii=False))
