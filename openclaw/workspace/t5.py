import requests, json, threading, queue, time
q = queue.Queue()
def listener():
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=1800)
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
def post(p): return requests.post(f'http://127.0.0.1:18080{endpoint}', json=p, timeout=60)
def wait_id(i, timeout):
    dl=time.time()+timeout
    while time.time()<dl:
        try: d=q.get(timeout=5)
        except queue.Empty: continue
        try: obj=json.loads(d)
        except Exception: continue
        if obj.get('id')==i: return obj
    return None
post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}})
wait_id(1,20)
post({'jsonrpc':'2.0','method':'notifications/initialized'})
time.sleep(1)
rid=10
out={}
for kw in ['旅游攻略','旅行','出游','打卡','旅游']:
    rid+=1
    post({'jsonrpc':'2.0','id':rid,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':kw}}})
    obj=wait_id(rid,300)
    if obj is None:
        print("TIMEOUT",kw); continue
    if 'error' in obj:
        print("ERR",kw,obj['error']); continue
    txt=obj['result']['content'][0]['text']
    print("=== ",kw," len:",len(txt))
    print(txt[:600])
    out[kw]=txt
json.dump(out, open(r'C:\ADHD_agent\openclaw\workspace\uploads\xhs_raw_20261117.json','w',encoding='utf-8'), ensure_ascii=False)
