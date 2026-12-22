import requests, json, threading, time
MCP_BASE='http://localhost:18080'
s=requests.Session()
r=s.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
ep=None
for line in r.iter_lines():
    line=line.decode()
    if line.startswith('data:'):
        ep=line[5:].strip(); break
print('endpoint',ep)
sid=ep.split('session_id=')[1]
result=None
def reader():
    global result
    for line in r.iter_lines():
        line=line.decode()
        if line.startswith('data:'):
            try: d=json.loads(line[5:])
            except: continue
            if d.get('id')==99:
                result=d
                break
t=threading.Thread(target=reader,daemon=True); t.start()
time.sleep(1)
s.post(f'{MCP_BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':99,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=30)
for i in range(240):
    if result: break
    time.sleep(1)
r.close()
print(json.dumps(result,ensure_ascii=False)[:4000] if result else 'TIMEOUT')
