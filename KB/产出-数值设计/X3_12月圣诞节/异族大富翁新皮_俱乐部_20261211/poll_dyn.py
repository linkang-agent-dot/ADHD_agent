"""poll_all.py 的动态版：单进程顺序轮询，每轮重新从 batch_plan 读出「已有服务端ID、未 success/failed」的全部任务（raw/matte/sbs 都算），
完成的调 poll_fill.py 单次下载回填。这样后续新提交的任务不用再开第二个轮询进程。
用法：python poll_dyn.py [max_rounds=80]；连续 idle_rounds 轮没有待轮询任务就退出。"""
import subprocess, sys, time, json, importlib.util
from pathlib import Path
R = Path(__file__).parent; S = Path('C:/Users/linkang/.claude/skills/x3-media')
spec = importlib.util.spec_from_file_location('pg', S / 'scripts/poll_grfal.py'); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
max_rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 80; idle = 0


def pending():
    plan = json.loads((R / 'batch_plan.json').read_text(encoding='utf-8')); out = {}
    for x in plan['generation_tasks'] + plan['processing_tasks']:
        t = json.loads((S / 'state/tasks' / (x['task_id'] + '.json')).read_text(encoding='utf-8'))
        sid = (t.get('params') or {}).get('_grfal_task_id') or (t.get('result') or {}).get('server_task_id')
        if sid and t.get('status') not in ('success', 'failed'):
            out[x['task_id']] = (sid, x.get('stage', 'raw'), x['skin'], x['action'])
    return out


for rnd in range(max_rounds):
    todo = pending()
    for tid, (sid, stage, skin, act) in todo.items():
        try: d = pg.check(sid)
        except Exception as e: print(rnd, tid, 'check err', e, flush=True); continue
        st = str(d.get('status', '')).lower()
        if d.get('success') is False and d.get('error'):  # 12-11：内容审核拦截等终态不带 status，交 mark_gate.py 标 failed
            subprocess.run([sys.executable, str(R / 'mark_gate.py')], capture_output=True); print(rnd, stage, skin, act, tid, 'FINISHED', 'GATE/ERROR', flush=True); continue
        if pg.is_done(d) or st in ('failed', 'error'):
            r = subprocess.run([sys.executable, str(R / 'poll_fill.py'), tid, sid, '1'], capture_output=True, text=True, encoding='utf-8', errors='replace')
            print(rnd, stage, skin, act, tid, 'FINISHED', st, r.stdout.strip().splitlines()[-1:] if r.stdout else r.stderr[-200:], flush=True)
    left = len(pending()); print(rnd, time.strftime('%H:%M:%S'), 'pending', left, flush=True)
    idle = idle + 1 if left == 0 else 0
    if idle >= 12: break
    time.sleep(90)
print('EXIT')
