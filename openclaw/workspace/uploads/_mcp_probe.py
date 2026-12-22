import requests, json, threading, time, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = 'http://127.0.0.1:18080'
s = requests.Session()
r = s.get(f'{BASE}/sse', stream=True, timeout=300)
endpoint = None
for line in r.iter_lines():
    line = line.decode()
    if line.startswith('data:'):
        endpoint = line[5:].strip()
        break
print('EP', endpoint, flush=True)

collected = []
def reader():
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            collected.append(line[5:].strip())

t = threading.Thread(target=reader, daemon=True)
t.start()

resp = requests.post(f'{BASE}{endpoint}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=60)
print('POST:', resp.text[:300], flush=True)

for i in range(60):
    time.sleep(5)
    for c in list(collected):
        try:
            j = json.loads(c)
        except Exception:
            continue
        collected.remove(c)
        if j.get('id') == 1:
            print('RESULT:', json.dumps(j, ensure_ascii=False)[:3000], flush=True)
            raise SystemExit(0)
    print('waiting', i, flush=True)
print('TIMEOUT', flush=True)
