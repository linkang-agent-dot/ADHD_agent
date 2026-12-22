"""轮询 GRFal 服务端任务 -> 下载 -> 回填 x3-media task json（status/saved_to/candidates url）。
用法：python poll_fill.py <x3-media task_id> <grfal server task id> [tries=30]
media-worker 只提交不等（不能前台 sleep），轮询归主 agent；本脚本后台跑。
"""
import json, sys, datetime, importlib.util
from pathlib import Path

S = Path('C:/Users/linkang/.claude/skills/x3-media')
spec = importlib.util.spec_from_file_location('pg', S / 'scripts/poll_grfal.py'); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
tid, sid = sys.argv[1], sys.argv[2]; tries = int(sys.argv[3]) if len(sys.argv) > 3 else 30
tp = S / 'state/tasks' / f'{tid}.json'; t = json.loads(tp.read_text(encoding='utf-8')); p = t['params']
import time, os, urllib.request
res = None
for i in range(tries):
    d = pg.check(sid); st = str(d.get('status', '')).lower(); print(i, st, flush=True)
    if pg.is_done(d):
        res = d; break
    if st in ('failed', 'error'):
        t['status'] = 'failed'; t['error'] = {'message': json.dumps(d, ensure_ascii=False)[:800], 'server_task_id': sid}
        t['finished_at'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds'); tp.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding='utf-8'); sys.exit(1)
    time.sleep(60)
if res is None:
    print('timeout, same server id can be re-polled'); sys.exit(3)
us = pg.urls_of(res); out = Path(p['output_dir']); out.mkdir(parents=True, exist_ok=True); saved = []; cands = []
for n, u in enumerate(us):
    base, ext = os.path.splitext(p['output_filename']); ext2 = os.path.splitext(u.split('?')[0])[1] or ext
    dst = out / (p['output_filename'] if n == 0 else f'{base}_alt{n}{ext2}')
    urllib.request.urlretrieve(u, dst); saved.append(dst.as_posix()); cands.append({'url': u, 'local_path': dst.as_posix()}); print('saved', dst, dst.stat().st_size)
t['status'] = 'success'; t['finished_at'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
t['result'].update({'saved_to': saved, 'candidates': cands, 'url': us[0] if us else None, 'backend': 'grfal', 'server_task_id': sid})
tp.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding='utf-8'); print('DONE', tid)
