import requests, json, sys, threading, queue, time
sys.stdout.reconfigure(encoding='utf-8')
MCP_BASE = 'http://localhost:18080'
q = queue.Queue()

def reader():
    r = requests.get(f'{MCP_BASE}/sse', stream=True, timeout=600)
    for line in r.iter_lines():
        if not line:
            continue
        line = line.decode('utf-8', 'ignore')
        if line.startswith('data:'):
            q.put(line[5:].strip())

threading.Thread(target=reader, daemon=True).start()
ep = q.get(timeout=30)
print('ENDPOINT:', ep)
sid = ep.split('session_id=')[1]
requests.post(f'{MCP_BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'c','version':'1'}}})
time.sleep(1)
requests.post(f'{MCP_BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','method':'notifications/initialized'})
r = requests.post(f'{MCP_BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':99,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}})
print('POST:', r.status_code, r.text[:500])
t0=time.time()
while time.time()-t0 < 180:
    try:
        d = q.get(timeout=5)
    except queue.Empty:
        continue
    print('SSE:', d[:2000])
