import requests, json
MCP_BASE='http://localhost:18080'
s=requests.Session()
r=s.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
ep=None
for line in r.iter_lines():
    line=line.decode()
    if line.startswith('data:'):
        ep=line[5:].strip(); break
r.close()
sid=ep.split('session_id=')[1]
resp=s.post(f'{MCP_BASE}/messages/?session_id={sid}', json={'jsonrpc':'2.0','id':99,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游'}}}, timeout=180)
print(resp.text[:3000])
