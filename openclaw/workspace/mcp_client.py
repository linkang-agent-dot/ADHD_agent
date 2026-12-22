import json, threading, queue, requests, time, sys
sys.stdout.reconfigure(encoding='utf-8')

class MCP:
    def __init__(self, base='http://localhost:18080'):
        self.base = base
        self.s = requests.Session()
        self.q = queue.Queue()
        r = self.s.get(f'{base}/sse', stream=True, timeout=600)
        self.endpoint = None
        def reader():
            for line in r.iter_lines():
                line = line.decode(errors='ignore')
                if line.startswith('data:'):
                    d = line[5:].strip()
                    if self.endpoint is None:
                        self.endpoint = d
                        self.q.put(('ep', d))
                    else:
                        try:
                            self.q.put(('msg', json.loads(d)))
                        except Exception:
                            self.q.put(('raw', d))
        threading.Thread(target=reader, daemon=True).start()
        while self.endpoint is None:
            time.sleep(0.1)

    def post(self, obj):
        self.s.post(f'{self.base}{self.endpoint}', json=obj, timeout=30)

    def wait(self, rid, timeout=60):
        end = time.time() + timeout
        while time.time() < end:
            try:
                kind, val = self.q.get(timeout=5)
            except queue.Empty:
                continue
            if kind == 'msg' and val.get('id') == rid:
                return val
        return None

    def initialize(self):
        rid = 1
        self.post({'jsonrpc':'2.0','id':rid,'method':'initialize','params':{
            'protocolVersion':'2024-11-05','capabilities':{},
            'clientInfo':{'name':'openclaw','version':'1.0'}}})
        res = self.wait(rid, 30)
        print('INIT:', json.dumps(res, ensure_ascii=False)[:300])
        self.post({'jsonrpc':'2.0','method':'notifications/initialized','params':{}})
        return res

    def call(self, name, args, timeout=180):
        self.initialize()
        rid = int(time.time()*1000) % 1000000
        self.post({'jsonrpc':'2.0','id':rid,'method':'tools/call',
                   'params':{'name':name,'arguments':args}})
        return self.wait(rid, timeout)

if __name__ == '__main__':
    m = MCP()
    kw = sys.argv[1] if len(sys.argv) > 1 else '旅游'
    res = m.call('crawl_search', {'platform':'xhs','store_type':'json','keywords':kw})
    print(json.dumps(res, ensure_ascii=False)[:3000])
