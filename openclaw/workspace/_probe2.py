import requests, json, threading, queue, time, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = 'http://127.0.0.1:18080'
s = requests.Session()
r = s.get(BASE + '/sse', stream=True, timeout=None, headers={'Accept': 'text/event-stream'})
state = {'endpoint': None}
q = queue.Queue()
def reader(resp):
    for raw in resp.iter_lines():
        if not raw: continue
        line = raw.decode('utf-8','ignore')
        if line.startswith('data:'):
            d = line[5:].strip()
            if '/messages/' in d:
                state['endpoint'] = d
            else:
                try: q.put_nowait(json.loads(d))
                except: pass
threading.Thread(target=reader, args=(r,), daemon=True).start()
time.sleep(2)

def call(method, params=None, timeout=300):
    req_id = int(time.time()*1000) % 100000
    payload = {'jsonrpc':'2.0','id':req_id,'method':method}
    if params is not None: payload['params'] = params
    s.post(BASE + state['endpoint'], json=payload, timeout=30)
    deadline = time.time()+timeout
    while time.time() < deadline:
        try: msg = q.get(timeout=15)
        except queue.Empty: continue
        if msg.get('id') == req_id: return msg
    return None

call('initialize', {'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'probe','version':'1.0'}})
s.post(BASE + state['endpoint'], json={'jsonrpc':'2.0','method':'notifications/initialized'}, timeout=10)
time.sleep(1)

res = call('tools/call', {'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}, timeout=280)
print(json.dumps(res, ensure_ascii=False)[:2000])
