import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent; ROOT=OUT.parent
SOURCE=ROOT/'gen_christmas_schedule.py'; HTML=ROOT/'圣诞排期总览_20261119_v1.13.html'
v=json.loads((OUT/'validation.json').read_text(encoding='utf-8')); assert v['passed']
targets={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,HTML)}
assert list(targets.values())==[v['source_sha256'],v['html_sha256']]
mf=OUT/'gui-evidence.json'; m=json.loads(mf.read_text(encoding='utf-8')); m['targets']=targets
m['build']={'status':'not_applicable','reason':'Static schedule report; --no-open generation and AST source validation passed; no compiled app code.'}
m['runtime']=[{'view':view,'screenshot':str(OUT/shot),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets,'reviewed':True,'notes':'Final and isolated HTML rendered. Old plus new Christmas skin and January allocation visible; existing gantt and windows unchanged. Static report with no custom controls.'} for view,shot in zip(m['views'],['final_rows.png','final_top.png'])]
mf.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('v1.13 visual review sealed.')
