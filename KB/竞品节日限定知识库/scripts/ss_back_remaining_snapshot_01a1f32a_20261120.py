"""Compact retained remainder and existing capture failure evidence for choosing next resource-only batch."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
a={r['id']:r for r in read(D/'后半原prefab动态审计.json')['records']}
rows=[]
for r in read(D/'范围与进度.json')['records']:
 if r.get('delegated_to') or r['qualified']:continue
 rows.append(dict(id=r['id'],name=r['name'],state=r['state'],scripts=[s['class'] for s in a[r['id']].get('original_attached_scripts',[])],counts=a[r['id']].get('component_counts'),existing_notes={k:v for k,v in r.items() if any(s in k for s in ('reason','block','gap'))}))
print(json.dumps([dict(id=r['id'],name=r['name'],state=r['state'],notes={k:str(v)[:180] for k,v in r['existing_notes'].items()}) for r in rows if not r['scripts'] and r['counts']],ensure_ascii=False))
