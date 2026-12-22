import requests, json, threading, queue, time
MCP='http://127.0.0.1:18080'
s=requests.Session(); q=queue.Queue(); sid=[None]
r=s.get(MCP+'/sse', stream=True, timeout=None)
def rd():
    for raw in r.iter_lines():
        if not raw: continue
        line=raw.decode('utf-8','ignore')
        if line.startswith('data:'):
            d=line[5:].strip()
            if 'session_id=' in d: sid[0]=d.split('session_id=')[1]
            else: q.put(d)
threading.Thread(target=rd,daemon=True).start()
for _ in range(50):
    if sid[0]: break
    time.sleep(0.2)
def raw_post(payload):
    return s.post(MCP+f'/messages/?session_id={sid[0]}',json=payload,timeout=30).text
def wait(eid,timeout=60):
    dl=time.time()+timeout
    while time.time()<dl:
        try: m=q.get(timeout=5)
        except queue.Empty: continue
        try: o=json.loads(m)
        except: continue
        if o.get('id')==eid: return o
    return None
print('init:', raw_post({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}}))
print('waitinit:', json.dumps(wait(1),ensure_ascii=False)[:800])
print('notif:', raw_post({'jsonrpc':'2.0','method':'notifications/initialized'}))
print('tools:', raw_post({'jsonrpc':'2.0','id':2,'method':'tools/list','params':{}}))
print('waittools:', json.dumps(wait(2),ensure_ascii=False)[:3000])
