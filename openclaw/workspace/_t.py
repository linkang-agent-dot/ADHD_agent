import requests, json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
s = requests.Session()
r = s.get('http://127.0.0.1:18080/sse', stream=True, timeout=15)
ep=None
for line in r.iter_lines():
    line=line.decode()
    if line.startswith('data:'):
        ep=line[5:].strip(); break
r.close()
print('endpoint:', ep)
resp = s.post(f'http://127.0.0.1:18080{ep}', json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=180)
print('RAW len', len(resp.text))
print(resp.text[:3000])
