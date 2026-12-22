import requests, json, threading, queue, sys, time
sys.stdout.reconfigure(encoding='utf-8')

BASE='http://localhost:18080'
s=requests.Session()
q=queue.Queue()
epq=queue.Queue()

def reader():
    r=s.get(f'{BASE}/sse', stream=True, timeout=900)
    for line in r.iter_lines():
        if not line: continue
        line=line.decode('utf-8', errors='ignore')
        if line.startswith('data:'):
            data=line[5:].strip()
            if data.startswith('/messages'):
                epq.put(data)
            else:
                try:
                    q.put(json.loads(data))
                except Exception:
                    q.put({'raw': data})
threading.Thread(target=reader, daemon=True).start()

ep=epq.get(timeout=15)
sid=ep.split('session_id=')[1]
print('sid', sid, flush=True)

def send(method, params, rid=1):
    s.post(f'{BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':rid,'method':method,'params':params}, timeout=60)

def wait(rid, timeout=60):
    end=time.time()+timeout
    while time.time()<end:
        try:
            m=q.get(timeout=5)
        except queue.Empty:
            continue
        if m.get('id')==rid:
            return m
    return None

# init
send('initialize', {'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}})
r=wait(1, 20)
print('init', json.dumps(r, ensure_ascii=False)[:500], flush=True)

send('notifications/initialized', {}, rid=None) if False else s.post(f'{BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','method':'notifications/initialized'}, timeout=30)

send('tools/list', {}, rid=2)
r=wait(2, 30)
print('tools', json.dumps(r, ensure_ascii=False)[:4000], flush=True)
