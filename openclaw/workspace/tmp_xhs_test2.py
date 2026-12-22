import requests, json, threading, queue
q = queue.Queue()
r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=600, headers={'Accept':'text/event-stream'})
gen = r.iter_lines()
endpoint=None
for raw in gen:
    line=raw.decode('utf-8','ignore')
    if line.startswith('data:'):
        endpoint=line[5:].strip(); break
print('EP', endpoint)
def reader():
    for raw in gen:
        if not raw: continue
        line=raw.decode('utf-8','ignore')
        if line.startswith('data:'):
            q.put(line[5:].strip())
threading.Thread(target=reader,daemon=True).start()
resp = requests.post(f'http://127.0.0.1:18080{endpoint}', json={
 'jsonrpc':'2.0','id':1,'method':'tools/call',
 'params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=60)
print('POST:', resp.text[:200])
try:
    out=q.get(timeout=300)
except Exception as e:
    out=None; print('timeout',e)
print('RESULT:', (out or '')[:4000])
