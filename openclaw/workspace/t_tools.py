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
            if 'session_id=' in d: sid[0]=d.split('session_id=')[1]; q.put({'sid':sid[0]})
            else: q.put(d)
threading.Thread(target=rd,daemon=True).start()
for _ in range(50):
    if sid[0]: break
    time.sleep(0.2)
def call(name=None,args=None,method="tools/list",timeout=60):
    eid=int(time.time()*1000)%1000000
    p={'jsonrpc':'2.0','id':eid,'method':method}
    if method=='tools/call': p['params']={'name':name,'arguments':args or {}}
    elif args: p['params']=args
    s.post(MCP+f'/messages/?session_id={sid[0]}',json=p,timeout=30)
    dl=time.time()+timeout
    while time.time()<dl:
        try: m=q.get(timeout=5)
        except queue.Empty: continue
        if isinstance(m,dict): continue
        try: o=json.loads(m)
        except: continue
        if o.get('id')==eid: return o
    return None
print(json.dumps(call(), ensure_ascii=False)[:4000])
