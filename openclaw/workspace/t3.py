import requests, json, threading, queue, time
q = queue.Queue()
def listener():
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=600)
    for line in r.iter_lines():
        if not line: continue
        line=line.decode('utf-8','ignore')
        if line.startswith('data:'): q.put(line[5:].strip())
threading.Thread(target=listener,daemon=True).start()
time.sleep(2)
endpoint=None
while not q.empty():
    d=q.get()
    if '/messages/?session_id=' in d: endpoint=d; break
requests.post(f'http://127.0.0.1:18080{endpoint}', json={'jsonrpc':'2.0','id':1,'method':'tools/list','params':{}}, timeout=60)
deadline=time.time()+60
while time.time()<deadline:
    try: d=q.get(timeout=5)
    except queue.Empty: continue
    try: obj=json.loads(d)
    except Exception: continue
    if obj.get('id')==1:
        print(json.dumps(obj,ensure_ascii=False)[:6000]); break
