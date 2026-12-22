"""等 batch_plan 里全部任务到终态（success/failed）就退出。用法：python wait_all.py [max_min=9]"""
import json, time, sys
from pathlib import Path
R = Path(__file__).parent; S = Path('C:/Users/linkang/.claude/skills/x3-media/state/tasks'); mx = int(sys.argv[1]) if len(sys.argv) > 1 else 9
time.sleep(75)
for i in range(mx * 2):
    plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8')); xs = plan['generation_tasks'] + plan['processing_tasks']
    ss = [json.loads((S / (x['task_id'] + '.json')).read_text(encoding='utf-8')).get('status') for x in xs]
    if all(s in ('success', 'failed') for s in ss): print('ALL DONE', ss.count('failed'), 'failed'); break
    time.sleep(30)
else: print('TIMEOUT', ss)
