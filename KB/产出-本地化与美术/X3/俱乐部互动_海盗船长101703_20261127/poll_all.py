"""单进程顺序轮询多个 GRFal 任务（省内存，替代每任务一个后台轮询）。
用法：python poll_all.py <task_id>=<server_id> ... ；每 90s 一轮，完成的调 poll_fill.py 单次下载回填。"""
import subprocess, sys, time, importlib.util
from pathlib import Path
S = Path(r'C:\Users\linkang\.agents\skills\x3-media')
spec = importlib.util.spec_from_file_location('pg', S / 'scripts/poll_grfal.py'); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
todo = dict(a.split('=') for a in sys.argv[1:]); here = Path(__file__).parent
for rnd in range(40):
    for tid, sid in list(todo.items()):
        try: d = pg.check(sid)
        except Exception as e: print(rnd, tid, 'check err', e, flush=True); continue
        st = str(d.get('status', '')).lower()
        if pg.is_done(d) or st in ('failed', 'error'):
            r = subprocess.run([sys.executable, str(here / 'poll_fill.py'), tid, sid, '1'], capture_output=True, text=True, encoding='utf-8', errors='replace')
            print(rnd, tid, 'FINISHED', st, r.stdout.strip().splitlines()[-1:] if r.stdout else r.stderr[-200:], flush=True); todo.pop(tid)
    print(rnd, 'pending', len(todo), flush=True)
    if not todo: break
    time.sleep(90)
print('ALL_DONE' if not todo else f'TIMEOUT {todo}')
