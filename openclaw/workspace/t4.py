import requests, json, threading, queue, time
q = queue.Queue()
def listener():
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=900)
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
print("EP",endpoint)
def post(payload):
    return requests.post(f'http://127.0.0.1:18080{endpoint}', json=payload, timeout=60)
post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}})
time.sleep(2)
post({'jsonrpc':'2.0','method':'notifications/initialized'})
time.sleep(1)
post({'jsonrpc':'2.0','id':2,'method':'tools/list','params':{}})
deadline=time.time()+30
while time.time()<deadline:
    try: d=q.get(timeout=5)
    except queue.Empty: continue
    try: obj=json.loads(d)
    except Exception: continue
    if obj.get('id')==1:
        print("INIT OK"); break
deadline=time.time()+30
while time.time()<deadline:
    try: d=q.get(timeout=5)
    except queue.Empty: continue
    try: obj=json.loads(d)
    except Exception: continue
    if obj.get('id')==2:
        for t in obj['result']['tools']:
            print(t['name'], json.dumps(t.get('inputSchema',{}),ensure_ascii=False)[:400])
        break
