"""Read-only remaining front157 source classifications for the next restoration step; no qualification."""
import hashlib,json
from collections import Counter
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));scope=current_scope();pending=read(Path(read(A/'当前剩余.json')['manifest']))['records'];claimed=set()
for p in A.glob('认领_前段Visibility*.json'):claimed.update(read(p)['ids'])
rows=[]
for rec in pending:
 if rec['id'] not in scope['first']&scope['active'] or rec['id'] in claimed or rec['blocker']!='original_Night_runtime_unclosed':continue
 p=Path(rec['source_profile']);assert hashlib.sha256(p.read_bytes()).hexdigest()==rec['source_profile_sha256'];src=read(p);ns=[s for s in src['scripts'] if s['class']=='NightElement'];assert ns
 def null_scope(s):
  t=s['source_fields'];return t['type'] in [0,2147483647] and not any(t[k]['m_PathID'] for k in ['inAnim','inSprite','inLight']) and not t['inAmbientIntensity'] and not t['inBloom']
 rows.append({'id':rec['id'],'all_original_Night_nullable_Visibility_scope':all(null_scope(s) for s in ns),'night_types':dict(Counter(s['source_fields']['type'] for s in ns)),'other_classes':sorted({s['class'] for s in src['scripts'] if s['class']!='NightElement'}),'other_scripts':[{k:s[k] for k in ['class','source_fields']} for s in src['scripts'] if s['class']!='NightElement'],'has_PS_or_Animator':bool(src['component_counts'].get('ParticleSystem',0) or src['component_counts'].get('Animator',0)),'component_counts':src['component_counts'],'source_profile':str(p),'source_profile_sha256':rec['source_profile_sha256']})
out=E/'来源证据/余项Night原字段候选_1512.json';out.write_text(json.dumps({'records':rows,'qualified_count':0,'source_only_no_render_or_approval':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'path':str(out),'count':len(rows),'groups':dict(Counter(('nullable' if r['all_original_Night_nullable_Visibility_scope'] else 'other_fields')+'|'+','.join(r['other_classes'])+'|dynamic='+str(r['has_PS_or_Animator']) for r in rows)),'nullable_dynamic_ids':[r['id'] for r in rows if r['all_original_Night_nullable_Visibility_scope'] and r['has_PS_or_Animator']]},ensure_ascii=False))
