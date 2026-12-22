import requests, json, threading, queue
q = queue.Queue()
r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=600, headers={'Accept':'text/event-stream'})
gen = r.iter_lines()
endpoint=None
for raw in gen:
    line=raw.decode('utf-8','ignore')
    if line.startswith('data:'):
        endpoint=line[5:].strip(); break
def reader():
    for raw in gen:
        if not raw: continue
        line=raw.decode('utf-8','ignore')
        if line.startswith('data:'):
            q.put(line[5:].strip())
threading.Thread(target=reader,daemon=True).start()
resp = requests.post(f'http://127.0.0.1:18080{endpoint}', json={
 'jsonrpc':'2.0','id':1,'method':'tools/list','params':{}}, timeout=60)
out=q.get(timeout=60)
print(out[:4000])
