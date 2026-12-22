import requests, json, threading, queue, time, sys
sys.stdout.reconfigure(encoding='utf-8')
q=queue.Queue(); s=requests.Session()
def reader():
    r=s.get('http://localhost:18080/sse', stream=True, timeout=600)
    for line in r.iter_lines():
        line=line.decode()
        if line.startswith('data:'):
            q.put(line[5:].strip())
threading.Thread(target=reader,daemon=True).start()
ep=q.get(timeout=15)
msg='http://localhost:18080'+ep
def call(method, params=None, rid=None, wait=240):
    body={'jsonrpc':'2.0','method':method}
    if rid is not None: body['id']=rid
    if params is not None: body['params']=params
    s.post(msg, json=body, timeout=30)
    if rid is None: return None
    t0=time.time()
    while time.time()-t0<wait:
        try: m=q.get(timeout=15)
        except queue.Empty: continue
        try: d=json.loads(m)
        except: continue
        if d.get('id')==rid: return d
    return None
print(call('initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}},1))
call('notifications/initialized',None,None)
kw=sys.argv[1] if len(sys.argv)>1 else '旅游'
r=call('tools/call',{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':kw}},2,wait=300)
print(json.dumps(r,ensure_ascii=False)[:3000])
