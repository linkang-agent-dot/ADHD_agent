import requests, json
r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=10)
ep=None
for line in r.iter_lines():
    l=line.decode()
    if l.startswith('data:'):
        ep=l[5:].strip(); break
r.close()
resp = requests.post(f'http://127.0.0.1:18080{ep}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=180)
print(resp.text[:3000])
