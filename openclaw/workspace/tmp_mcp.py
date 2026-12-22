import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')
s = requests.Session()
r = s.get('http://127.0.0.1:18080/sse', stream=True, timeout=15)
endpoint=None
for line in r.iter_lines():
    line=line.decode()
    if line.startswith('data:'):
        endpoint=line[5:].strip(); break
r.close()
sid=endpoint.split('session_id=')[1]
resp=s.post(f'http://127.0.0.1:18080/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=180)
print(resp.text[:3000])
