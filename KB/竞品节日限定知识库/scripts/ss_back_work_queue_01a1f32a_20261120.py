"""Compact current owned remainder, including exact source script class inventory."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));audit={r['id']:r for r in read(D/'后半原prefab动态审计.json')['records']}
for r in read(D/'范围与进度.json')['records']:
 if r.get('delegated_to') or r['qualified']:continue
 a=audit[r['id']];print(json.dumps(dict(id=r['id'],name=r['name'],dynamic=r.get('has_dynamic'),scripts=[s['class'] for s in a.get('original_attached_scripts',[])],state=r['state'],reason=str(r.get('native_blocker',r.get('reason',r.get('visual_blocker',''))))[:160]),ensure_ascii=False))
