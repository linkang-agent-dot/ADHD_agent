import requests, json, threading, queue, time, sys
sys.stdout.reconfigure(encoding='utf-8')
BASE = 'http://localhost:18080'

q = queue.Queue()
def reader():
    r = requests.get(f'{BASE}/sse', stream=True, timeout=600)
    for line in r.iter_lines():
        line = line.decode(errors='ignore')
        if line.startswith('data:'):
            q.put(line[5:].strip())
    r.close()
threading.Thread(target=reader, daemon=True).start()
ep = q.get(timeout=10)
print('EP:', ep)

def post(msg):
    requests.post(f'{BASE}{ep}', json=msg, timeout=30)

def wait_id(i, timeout=200):
    deadline = time.time()+timeout
    while time.time() < deadline:
        try:
            msg = q.get(timeout=deadline-time.time())
        except queue.Empty:
            break
        try: obj = json.loads(msg)
        except Exception: continue
        if obj.get('id') == i:
            return obj
    return None

post({'jsonrpc':'2.0','id':0,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}})
init = wait_id(0, 30)
print('INIT:', json.dumps(init, ensure_ascii=False)[:800] if init else None)
post({'jsonrpc':'2.0','method':'notifications/initialized'})

post({'jsonrpc':'2.0','id':2,'method':'tools/list','params':{}})
tl = wait_id(2, 60)
print('TOOLS:', json.dumps(tl, ensure_ascii=False)[:2000] if tl else None)

post({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}})
res = wait_id(1, 240)
print('CALL:', json.dumps(res, ensure_ascii=False)[:5000] if res else 'NO RESPONSE')
