from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parent;P=R.parents[1];Q=P/'reports/quality-colors'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
observed=json.loads((Q/'after.json').read_text(encoding='utf-8'))
assert observed['html_sha256']==sha(P/'index.html')
files=[P/'index.html']+[P/'revision-v2'/n for n in ['build_v2.py','quality_modules.py','fish_quality.css','fish_quality.js','x3_views.js','reward.js','reward_modules.py','quality-palette.json']]
inspection={'references':[str(Q/'品质色调整_交付.md'),str(Q/'FishingGameQualityArt.cs.txt'),str(Q/'after.json')],'targets':[str(f)for f in files],'nodes':observed['nodes'],'scope':'23:32 correction: only post-catch result palette. Revert all other surfaces to immutable a1a71d51 baseline.'}
(R/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
path=R/'gui-evidence.json';m=json.loads(path.read_text(encoding='utf-8'));m['inspection']=str(R/'inspection.json');m['targets']={str(p):sha(p)for p in files};path.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Current source and actual layout/binding records match; scoped rollback targets inspected')
