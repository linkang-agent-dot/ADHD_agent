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
wait_id(1,30)
post({'jsonrpc':'2.0','method':'notifications/initialized','params':{}})

kw = sys.argv[1] if len(sys.argv)>1 else '旅游'
post({'jsonrpc':'2.0','id':9,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':kw}}})
r = wait_id(9, 300)
if r and 'result' in r:
    txt = r['result']['content'][0]['text']
    print(txt[:5000])
else:
    print('ERR', json.dumps(r, ensure_ascii=False)[:2000])
