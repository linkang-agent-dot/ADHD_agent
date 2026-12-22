"""GRFal 提交/轮询小工具（沿用返场 B gen_images/gen_videos 的 submit-only + check-task 做法）。
python grf.py submit NAME TOOL PARAMS_JSON_FILE [key=path ...]   → _work/tasks/NAME.json
python grf.py poll NAME [NAME...]                                 → 下载到 _work/raw/NAME_r{i}.ext
"""
import os, sys, json, subprocess, time, urllib.request, ssl
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(chr(92), '/')
T = B + '/_work/tasks'; R = B + '/_work/raw'
G = 'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace'); o = r.stdout.strip()
    try: return json.loads(o[o.find('{'):])
    except Exception: return {'raw': o[-1500:], 'err': r.stderr[-800:]}
def submit(name, tool, pfile, files):
    tj = f'{T}/{name}.json'
    if os.path.exists(tj): print('exists, skip', name); return
    params = json.load(open(pfile, encoding='utf-8'))
    cmd = ['python', G, '--tool', tool, '--submit-only', '--params', json.dumps(params, ensure_ascii=False)]
    for f in files: cmd += ['--file', f]
    d = run(cmd); d.update(name=name, tool=tool, params=params, files_in=files)
    json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(name, d.get('task_id'), d.get('error'), d.get('validation_errors'), str(d.get('raw', ''))[:300])
def tok():
    try:
        s = json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json'), encoding='utf-8'))
        return s.get('access_token') or s.get('token')
    except Exception: return None
def poll(names, maxmin=40):
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    t0 = time.time()
    while time.time() - t0 < maxmin * 60:
        pend = 0
        for n in names:
            tj = f'{T}/{n}.json'; d = json.load(open(tj, encoding='utf-8'))
            if d.get('done') or not d.get('task_id'): continue
            s = run(['python', G, '--check-task', d['task_id']]); res = s.get('result')
            if s.get('success') and res:
                urls = res if isinstance(res, list) else [res]; out = []
                for i, u in enumerate(urls):
                    if u.startswith('/'): u = 'https://grfal.tap4fun.com' + u
                    fn = f"{R}/{n}_r{i + 1}.{u.rsplit('.', 1)[-1][:4]}"
                    req = urllib.request.Request(u, headers={'Authorization': 'Bearer ' + (tok() or '')})
                    try:
                        with urllib.request.urlopen(req, context=ctx, timeout=300) as r: open(fn, 'wb').write(r.read())
                    except Exception:
                        with urllib.request.urlopen(u, context=ctx, timeout=300) as r: open(fn, 'wb').write(r.read())
                    out.append(fn)
                d.update(done=True, result=urls, files=out); print('DONE', n, [os.path.basename(x) for x in out], flush=True)
            elif s.get('status') == 'failed' or (s.get('success') is False and s.get('status') not in ('running', 'pending')):
                d.update(done=True, failed=s); print('FAIL', n, json.dumps(s, ensure_ascii=False)[:900], flush=True)
            else: pend += 1
            json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if not pend: return
        time.sleep(25)
    print('TIMEOUT', names)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'submit': submit(a[1], a[2], a[3], a[4:])
    else: poll(a[1:])
