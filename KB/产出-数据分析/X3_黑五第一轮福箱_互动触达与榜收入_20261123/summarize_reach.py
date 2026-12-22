import json,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent
rows=json.loads((R/'reach_aggregate.json').read_text(encoding='utf-8'))
assert len(rows)==11, f'expected ten days plus ALL, got {len(rows)}'
whole=next(r for r in rows if r['d']=='ALL')
assert whole['visitors']>0 and 0<whole['clickers']<=whole['visitors']
out={k:whole[k] for k in ['visitors','clickers','clicks']}
out['rate']=out['clickers']/out['visitors']
out['daily']=[dict(day=r['d'],visitors=r['visitors'],clickers=r['clickers'],clicks=r['clicks'],rate=r['clickers']/r['visitors']) for r in rows if r['d']!='ALL']
(R/'reach_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
