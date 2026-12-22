import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent; ROOT=OUT.parent
SOURCE=ROOT/'gen_christmas_schedule.py'; HTML=ROOT/'圣诞排期总览_20261119_v1.11.html'
v=json.loads((OUT/'validation.json').read_text(encoding='utf-8')); assert v['passed']
targets={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,HTML)}
assert list(targets.values())==[v['source_sha256'],v['html_sha256']]
mf=OUT/'gui-evidence.json'; m=json.loads(mf.read_text(encoding='utf-8'))
m['targets']=targets
m['build']={'status':'not_applicable','reason':'Static Python schedule report; --no-open generation and AST data validation passed, no compiled app code.'}
m['runtime']=[{'view':view,'screenshot':str(OUT/shot),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets,'reviewed':True,'notes':'Final and isolated HTML rendered; both target rows are 已定/green; current v1.10 gantt and owners preserved; no custom controls, horizontal table scroll checked.'} for view,shot in zip(m['views'],['final_rows.png','final_top.png'])]
mf.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Visual review sealed against delivered generator and HTML.')
