"""查所有已提交未完成任务的服务端状态：success=false 且有 error（如内容审核拦截）→ task 标 failed，原话写进 error。不重提、不用 rescue。"""
import json, sys, datetime, importlib.util
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R = Path(__file__).parent; S = Path('C:/Users/linkang/.claude/skills/x3-media')
spec = importlib.util.spec_from_file_location('pg', S / 'scripts/poll_grfal.py'); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8'))
for x in plan['generation_tasks'] + plan['processing_tasks']:
    tp = S / 'state/tasks' / (x['task_id'] + '.json'); t = json.loads(tp.read_text(encoding='utf-8'))
    sid = t['params'].get('_grfal_task_id')
    if not sid or t['status'] in ('success', 'failed'): continue
    d = pg.check(sid)
    if d.get('success') is False and d.get('error'):
        t['status'] = 'failed'; t['error'] = {'message': d['error'], 'subject': d.get('subject'), 'server_task_id': sid, 'gate': '内容审核' in d['error']}
        t['finished_at'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
        tp.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding='utf-8'); print('FAILED', x['task_id'], d['error'], d.get('subject'))
    else:
        print('still', x['task_id'], str(d.get('status') or d.get('result', {}) and 'has-result')[:40])
