"""Read-only exact owned Night field audit; does not grant render qualification."""
import hashlib,json
from collections import Counter
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(Path(read(A/'当前剩余.json')['manifest']));rows=[]
for rec in m['records']:
 if rec['blocker']!='original_Night_runtime_unclosed':continue
 p=Path(rec['source_profile']);assert sha(p)==rec['source_profile_sha256'];r=read(p);assert sha(Path(r['source_file']))==r['source_sha256']
 ns=[s for s in r['scripts'] if s['class']=='NightElement'];assert ns
 kinds=Counter(s['source_fields']['type'] for s in ns)
 def restricted(s):
  t=s['source_fields'];return t['type']==0 and not any(t[k]['m_PathID'] for k in ['inAnim','inSprite','inLight']) and not t['inAmbientIntensity'] and not t['inBloom']
 rows.append({'id':rec['id'],'source_profile':str(p),'source_sha256':r['source_sha256'],'component_counts':r['component_counts'],'night_count':len(ns),'night_type_counts':dict(kinds),'matches_peer_Visibility_type0_field_scope':all(restricted(s) for s in ns),'other_classes':sorted({s['class'] for s in r['scripts'] if s['class']!='NightElement'}),'has_native_PS_or_Animator':bool(r['component_counts'].get('ParticleSystem',0) or r['component_counts'].get('Animator',0))})
assert len(rows)==120
D=E/'来源证据/本窗Night120_Visibility字段适用性.json';out={'count':120,'records':rows,'type0_field_scope_ids':[r['id'] for r in rows if r['matches_peer_Visibility_type0_field_scope']],'needs_original_type_correction_ids':[r['id'] for r in rows if not r['matches_peer_Visibility_type0_field_scope']],'qualified_count':0,'warning':'Field-scope match alone does not prove lifecycle, source serialization, world environment or visual qualification. Peer exact20 allowlist does not include own120.'};D.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'evidence':str(D),'type0_count':len(out['type0_field_scope_ids']),'pure_Night_native_dynamic_ids':[r['id'] for r in rows if r['matches_peer_Visibility_type0_field_scope'] and not r['other_classes'] and r['has_native_PS_or_Animator']],'needs_type_correction_count':len(out['needs_original_type_correction_ids'])},ensure_ascii=False))
