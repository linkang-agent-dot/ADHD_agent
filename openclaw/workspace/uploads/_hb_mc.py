import requests, json, sys, io, threading
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sid={'v':None}
r=requests.get('http://127.0.0.1:18080/sse',stream=True,timeout=10)
def rd():
    for line in r.iter_lines():
        line=line.decode('utf-8','ignore')
        if line.startswith('data:') and 'session_id=' in line:
            sid['v']=line[5:].strip(); break
t=threading.Thread(target=rd,daemon=True); t.start(); t.join(8)
print('endpoint',sid.get('v'))
if not sid.get('v'): sys.exit(1)
ep=sid['v']
resp=requests.post(f'http://127.0.0.1:18080{ep}',json={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':'旅游攻略'}}},timeout=120)
print(resp.text[:1500])
