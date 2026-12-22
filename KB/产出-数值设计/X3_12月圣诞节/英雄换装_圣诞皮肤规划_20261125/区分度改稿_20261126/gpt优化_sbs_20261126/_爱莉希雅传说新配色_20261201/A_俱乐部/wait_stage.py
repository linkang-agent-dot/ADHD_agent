"""等某阶段任务全部到终态（success/failed）就退出，给主 agent 一个完成通知。用法：python wait_stage.py raw|matte|sbs [max_min=40]"""
import json, sys, time
from pathlib import Path
R = Path(__file__).parent; S = Path('C:/Users/linkang/.claude/skills/x3-media'); st = sys.argv[1]; mx = int(sys.argv[2]) if len(sys.argv) > 2 else 40
for i in range(mx * 2):
    plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8'))
    xs = plan['generation_tasks'] if st == 'raw' else [x for x in plan['processing_tasks'] if x['stage'] == st]
    ss = [json.loads((S / 'state/tasks' / (x['task_id'] + '.json')).read_text(encoding='utf-8')).get('status') for x in xs]
    if all(s in ('success', 'failed') for s in ss): print('ALL DONE', ss); break
    time.sleep(30)
else: print('TIMEOUT', ss)
