import requests, json, sys, threading, queue, time
sys.stdout.reconfigure(encoding='utf-8')
MCP='http://localhost:18080'

def run(kw):
    s=requests.Session()
    q=queue.Queue()
    def reader():
        r=s.get(MCP+'/sse',stream=True,timeout=600)
        for line in r.iter_lines():
            l=line.decode('utf-8','ignore')
            if l.startswith('data:'):
                q.put(l[5:].strip())
    t=threading.Thread(target=reader,daemon=True); t.start()
    ep=q.get(timeout=15)
    sid=ep.split('session_id=')[1]
    req={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'crawl_search','arguments':{'platform':'xhs','store_type':'json','keywords':kw}}}
    def poster():
        try:
            s.post(f'{MCP}/messages/?session_id={sid}',json=req,timeout=180)
        except Exception as e:
            print('post err',e)
    threading.Thread(target=poster,daemon=True).start()
    deadline=time.time()+180
    while time.time()<deadline:
        try:
            msg=q.get(timeout=10)
        except queue.Empty:
            continue
        try:
            d=json.loads(msg)
        except Exception:
            continue
        if isinstance(d,dict) and d.get('id')==1 and 'result' in d:
            return d['result']['content'][0]['text']
    return None

for kw in ['旅游']:
    txt=run(kw)
    print('KW',kw,'RESULT:',(txt or '')[:2000])
