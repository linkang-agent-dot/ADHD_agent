import subprocess, json, os, sys, urllib.request, re
G = r'C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py'
OUT = r'C:\ADHD_agent\KB\产出-交互原型\X3_AI三维人物试做_20261021\21_v3\动作_被摸与睡觉\src'
os.makedirs(OUT, exist_ok=True)
tok = json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json')))
bearer = tok.get('access_token') or tok.get('token') or ''
for a in sys.argv[1:]:
    name, tid = a.split('=')
    r = subprocess.run([sys.executable, G, '--check-task', tid], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    urls = [u for u in re.findall(r'https?://[^"\s]+', r) if u.endswith('.glb')]
    if not urls: print('NOTREADY', name, r[:200].replace('\n',' ')); continue
    fn = os.path.join(OUT, name + '.glb')
    open(fn, 'wb').write(urllib.request.urlopen(urllib.request.Request(urls[0], headers={'Authorization': 'Bearer ' + bearer}), timeout=180).read())
    print('OK', name, os.path.getsize(fn))
