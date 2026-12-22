import requests, json, threading, queue, time
sess=requests.Session()
r=sess.get('http://127.0.0.1:18080/sse', stream=True, timeout=120)
q=queue.Queue()
def reader():
    for line in r.iter_lines():
        l=line.decode(errors='ignore')
        if l.startswith('data:'):
            q.put(l[5:].strip())
threading.Thread(target=reader,daemon=True).start()
ep=q.get(timeout=15)
sid=ep.split('session_id=')[1]
print('sid',sid)
resp=sess.post(f'http://127.0.0.1:18080/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=180)
print(resp.status_code)
deadline=time.time()+180
while time.time()<deadline:
    try:
        d=q.get(timeout=5)
    except queue.Empty:
        continue
    try:
        obj=json.loads(d)
    except: 
        print('RAW',d[:500]); continue
    if obj.get('id')==1:
        print(json.dumps(obj,ensure_ascii=False)[:4000])
        break
