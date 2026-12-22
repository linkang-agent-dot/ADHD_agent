import requests, json, threading, queue, time
q=queue.Queue()
s=requests.Session()
def reader():
    r=s.get('http://localhost:18080/sse', stream=True, timeout=300)
    for line in r.iter_lines():
        line=line.decode()
        if line.startswith('data:'):
            q.put(line[5:].strip())
threading.Thread(target=reader,daemon=True).start()
ep=q.get(timeout=15)
print('EP',ep)
resp=s.post(f'http://localhost:18080{ep}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=60)
print('POST',resp.status_code)
res=None
t0=time.time()
while time.time()-t0<180:
    try:
        m=q.get(timeout=10)
    except queue.Empty:
        continue
    try:
        d=json.loads(m)
    except: 
        print('RAW',m[:500]); continue
    if d.get('id')==1:
        res=d; break
print(json.dumps(res,ensure_ascii=False)[:4000])
