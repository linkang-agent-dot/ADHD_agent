import requests, json, threading, queue, time
q=queue.Queue(); s=requests.Session()
def reader():
    r=s.get('http://localhost:18080/sse', stream=True, timeout=300)
    for line in r.iter_lines():
        line=line.decode()
        if line.startswith('data:'):
            q.put(line[5:].strip())
threading.Thread(target=reader,daemon=True).start()
ep=q.get(timeout=15)
print('EP',ep)
s.post(f'http://localhost:18080{ep}', json={'jsonrpc':'2.0','id':2,'method':'tools/list','params':{}}, timeout=60)
t0=time.time()
while time.time()-t0<60:
    try: m=q.get(timeout=10)
    except queue.Empty: continue
    try: d=json.loads(m)
    except: continue
    if d.get('id')==2:
        print(json.dumps(d,ensure_ascii=False)[:5000]); break
