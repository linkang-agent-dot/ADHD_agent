"""轮询 tasks.tsv（每行: 名字<TAB>task_id）里的 GRFal 任务，完成就下载成 <dir>/<名字>_<i>.png。用法: python grfal_poll.py <tasks.tsv> <dir>"""
import json, subprocess, os, sys, time, urllib.request, ssl
CALL = os.path.expanduser('~/.claude/skills/grfal-api/scripts/call_grfal.py')
TOKEN = json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json')))['access_token']
tsv, d = sys.argv[1:3]
todo = dict(l.strip().split('\t') for l in open(tsv, encoding='utf-8') if l.strip())
for _ in range(90):
    for name, tid in list(todo.items()):
        if os.path.exists(f'{d}/{name}_0.png'): todo.pop(name); continue
        out = subprocess.run(['python', CALL, '--check-task', tid], capture_output=True).stdout.decode('utf-8', 'replace')
        try: j = json.loads(out[out.find('{'):out.rfind('}') + 1])
        except Exception: continue
        if j.get('status') in ('running', 'pending', 'queued'): continue
        res = j.get('result') or []
        if not res: print(name, 'FAILED', out[:300]); todo.pop(name); continue
        for i, p in enumerate(res):
            url = p if str(p).startswith('http') else 'https://grfal.tap4fun.com' + p
            req = urllib.request.Request(url, headers={'Authorization': f'Bearer {TOKEN}'})
            open(f'{d}/{name}_{i}.png', 'wb').write(urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=60).read())
        print(name, 'saved', len(res), flush=True); todo.pop(name)
    if not todo: break
    time.sleep(20)
print('left', list(todo))
