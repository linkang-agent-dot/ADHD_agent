import requests, json, threading, queue, sys, time
sys.stdout.reconfigure(encoding='utf-8')
results = queue.Queue()
r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=None)
threading.Thread(target=lambda: [results.put(l.decode()[5:].strip()) for l in r.iter_lines() if l and l.decode().startswith('data:')], daemon=True).start()
endpoint = results.get(timeout=10)
msg_url = f'http://127.0.0.1:18080{endpoint}'
print('endpoint', endpoint)

def wait_id(i, t=200):
    end = time.time()+t
    while time.time() < end:
        try:
            d = results.get(timeout=5)
        except queue.Empty:
            continue
        try:
            obj = json.loads(d)
        except Exception:
            continue
        if obj.get('id') == i:
            return obj
    return None

requests.post(msg_url, json={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'t','version':'1.0'}}}, timeout=15)
print('init:', json.dumps(wait_id(1), ensure_ascii=False)[:300])
requests.post(msg_url, json={'jsonrpc':'2.0','method':'notifications/initialized'}, timeout=10)
requests.post(msg_url, json={'jsonrpc':'2.0','id':2,'method':'tools/list'}, timeout=10)
tl = wait_id(2)
print('tools:', json.dumps(tl, ensure_ascii=False)[:2000])

req = {'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}
requests.post(msg_url, json=req, timeout=300)
res = wait_id(3, 300)
print('call result:', json.dumps(res, ensure_ascii=False)[:3000])
