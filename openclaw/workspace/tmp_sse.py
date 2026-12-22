import requests, json, sys, threading, queue, time
sys.stdout.reconfigure(encoding='utf-8')

BASE = 'http://127.0.0.1:18080'

s = requests.Session()
events = queue.Queue()
endpoint_holder = {}

def sse_reader():
    try:
        r = s.get(f'{BASE}/sse', stream=True, timeout=600)
        for raw in r.iter_lines():
            if not raw:
                continue
            line = raw.decode('utf-8', 'ignore')
            if line.startswith('data:'):
                data = line[5:].strip()
                if data.startswith('/'):
                    endpoint_holder['ep'] = data
                    events.put(('endpoint', data))
                else:
                    events.put(('msg', data))
    except Exception as e:
        events.put(('err', str(e)))

t = threading.Thread(target=sse_reader, daemon=True)
t.start()

ep = None
for _ in range(50):
    try:
        kind, val = events.get(timeout=2)
        if kind == 'endpoint':
            ep = val
            break
    except queue.Empty:
        pass
print('endpoint:', ep)
sid = ep.split('session_id=')[1]

def call(tool, args, timeout=300):
    s.post(f'{BASE}/messages/?session_id={sid}',
           json={'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
                 'params': {'name': tool, 'arguments': args}}, timeout=30)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            kind, val = events.get(timeout=5)
        except queue.Empty:
            continue
        if kind == 'msg':
            try:
                obj = json.loads(val)
            except Exception:
                print('RAW:', val[:500])
                continue
            if obj.get('id') == 99:
                return obj
    raise TimeoutError('no response')

# list tools first
s.post(f'{BASE}/messages/?session_id={sid}',
       json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list', 'params': {}}, timeout=30)
end = time.time() + 20
while time.time() < end:
    try:
        kind, val = events.get(timeout=3)
    except queue.Empty:
        continue
    if kind == 'msg':
        o = json.loads(val)
        if o.get('id') == 1:
            for t_ in o.get('result', {}).get('tools', []):
                print('TOOL:', t_['name'], json.dumps(t_.get('inputSchema', {}), ensure_ascii=False)[:300])
            break

print('=== calling crawl_search ===')
r = call('crawl_search', {'platform': 'xhs', 'store_type': 'json', 'keywords': '旅游'})
print(json.dumps(r, ensure_ascii=False)[:3000])
import sys as _s; _s.exit(0)
txt = r['result']['content'][0]['text']
print(txt[:4000])
