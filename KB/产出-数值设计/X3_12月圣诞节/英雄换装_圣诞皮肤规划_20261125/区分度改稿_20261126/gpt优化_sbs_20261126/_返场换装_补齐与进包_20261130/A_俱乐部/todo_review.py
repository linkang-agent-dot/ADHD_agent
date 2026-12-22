import json,sys
from pathlib import Path
R=Path('.');S=Path(r'C:\Users\linkang\.agents\skills\x3-media')
plan=json.loads(open('batch_plan.json',encoding='utf-8').read());rv=json.loads(open('source_review_map.json',encoding='utf-8').read())
ids=[x['task_id'] for x in plan['generation_tasks'] if x['task_id'] not in rv and json.loads((S/'state/tasks'/(x['task_id']+'.json')).read_text(encoding='utf-8'))['status']=='success']
print(' '.join(ids))
