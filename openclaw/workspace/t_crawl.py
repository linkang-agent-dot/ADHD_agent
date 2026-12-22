import requests, json
s = requests.Session()
r = s.get('http://localhost:18080/sse', stream=True, timeout=10)
ep=None
for line in r.iter_lines():
    line=line.decode()
    if line.startswith('data:'):
        ep=line[5:].strip(); break
sid=ep.split('session_id=')[1]
print('sid',sid)
resp = s.post(f'http://localhost:18080/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=120)
print(resp.text[:3000])
