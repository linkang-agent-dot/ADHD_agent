import requests, json, sys, threading, queue, time
sys.stdout.reconfigure(encoding='utf-8')
BASE = 'http://127.0.0.1:18080'
s = requests.Session()
events = queue.Queue()

def reader():
    try:
        r = s.get(f'{BASE}/sse', stream=True, timeout=900)
        for raw in r.iter_lines():
            if not raw: continue
            line = raw.decode('utf-8','ignore')
            if line.startswith('data:'):
                d = line[5:].strip()
                if d.startswith('/'): events.put(('ep', d))
                else: events.put(('msg', d))
    except Exception as e:
        events.put(('err', repr(e)))

threading.Thread(target=reader, daemon=True).start()
ep=None
for _ in range(50):
    try:
        k,v = events.get(timeout=2)
        if k=='ep': ep=v; break
    except queue.Empty: pass
sid = ep.split('session_id=')[1]
print('sid', sid)

def post(obj):
    s.post(f'{BASE}/messages/?session_id={sid}', json=obj, timeout=30)

def wait_id(mid, timeout=60):
    end=time.time()+timeout
    while time.time()<end:
        try: k,v=events.get(timeout=3)
        except queue.Empty: continue
        if k=='msg':
            try: o=json.loads(v)
            except Exception: continue
            if o.get('id')==mid: return o
    return None

post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}})
r=wait_id(1,30); print('init:', json.dumps(r,ensure_ascii=False)[:500])
post({'jsonrpc':'2.0','method':'notifications/initialized','params':{}})

post({'jsonrpc':'2.0','id':2,'method':'tools/list'})
r=wait_id(2,30)
if r and 'result' in r:
    for t in r['result']['tools']:
        print('TOOL:', t['name'], json.dumps(t.get('inputSchema',{}), ensure_ascii=False))
else:
    print('tools/list failed:', json.dumps(r,ensure_ascii=False)[:1000])
