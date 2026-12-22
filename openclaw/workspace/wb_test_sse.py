import requests, json, threading, time, sys
sys.stdout.reconfigure(encoding='utf-8')

r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=900)
msgs = []
ep = [None]
lock = threading.Lock()

def rd():
    for line in r.iter_lines():
        t = line.decode()
        if t.startswith('data:'):
            d = t[5:].strip()
            if ep[0] is None and d.startswith('/messages'):
                ep[0] = d
            else:
                with lock:
                    msgs.append(d)

threading.Thread(target=rd, daemon=True).start()
time.sleep(2)
U = f'http://127.0.0.1:18080{ep[0]}'
print('EP:', ep[0], flush=True)

def post(payload):
    return requests.post(U, json=payload, timeout=60)

post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}})
post({'jsonrpc':'2.0','method':'notifications/initialized'})
time.sleep(1)

kw = sys.argv[1] if len(sys.argv) > 1 else '旅游'
print('calling crawl_search', kw, flush=True)
post({'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':kw}}})

deadline = time.time() + 600
while time.time() < deadline:
    with lock:
        for m in msgs:
            try:
                j = json.loads(m)
            except Exception:
                continue
            if j.get('id') == 2:
                print('RESULT:', json.dumps(j, ensure_ascii=False)[:5000], flush=True)
                sys.exit(0)
    time.sleep(2)

print('TIMEOUT, msgs:', len(msgs))
for m in msgs:
    print('---', m[:500])
