import requests, json, threading, queue, sys, time
sys.stdout.reconfigure(encoding='utf-8')

BASE='http://localhost:18080'
s=requests.Session()
q=queue.Queue(); epq=queue.Queue()

def reader():
    r=s.get(f'{BASE}/sse', stream=True, timeout=1800)
    for line in r.iter_lines():
        if not line: continue
        line=line.decode('utf-8', errors='ignore')
        if line.startswith('data:'):
            data=line[5:].strip()
            if data.startswith('/messages'):
                epq.put(data)
            else:
                try: q.put(json.loads(data))
                except Exception: q.put({'raw': data})
threading.Thread(target=reader, daemon=True).start()

ep=epq.get(timeout=15); sid=ep.split('session_id=')[1]
URL=f'{BASE}/messages/?session_id={sid}'

def send(method, params, rid=None):
    body={'jsonrpc':'2.0','method':method,'params':params}
    if rid is not None: body['id']=rid
    s.post(URL, json=body, timeout=60)

def wait(rid, timeout=240):
    end=time.time()+timeout
    while time.time()<end:
        try: m=q.get(timeout=5)
        except queue.Empty: continue
        if m.get('id')==rid: return m
    return None

send('initialize', {'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}, 1)
wait(1,20)
s.post(URL, json={'jsonrpc':'2.0','method':'notifications/initialized'}, timeout=30)

rid=10
send('tools/call', {'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}, rid)
r=wait(rid, 240)
print(json.dumps(r, ensure_ascii=False)[:6000] if r else 'TIMEOUT', flush=True)
