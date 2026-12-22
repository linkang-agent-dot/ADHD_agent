import requests, json, threading, queue, time, sys

MCP_BASE = 'http://127.0.0.1:18080'

class SSEClient:
    def __init__(self):
        self.q = queue.Queue()
        self.endpoint = None
        self.sid = 0
        r = requests.get(MCP_BASE + '/sse', stream=True, timeout=900,
                         headers={'Accept': 'text/event-stream'})
        def run():
            for line in r.iter_lines():
                if not line:
                    continue
                line = line.decode('utf-8', 'ignore')
                if line.startswith('data:'):
                    data = line[5:].strip()
                    if data.startswith('/messages'):
                        self.endpoint = data
                    else:
                        self.q.put(data)
        threading.Thread(target=run, daemon=True).start()
        t0 = time.time()
        while time.time() - t0 < 20 and not self.endpoint:
            time.sleep(0.2)
        if not self.endpoint:
            raise Exception('no sse endpoint')
        # initialize
        self._post({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                    'params': {'protocolVersion': '2024-11-05', 'capabilities': {},
                               'clientInfo': {'name': 'openclaw', 'version': '1.0'}}})
        self._wait_id(1, 20)
        try:
            self._post({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        except Exception:
            pass

    def _post(self, body):
        requests.post(MCP_BASE + self.endpoint, json=body, timeout=120)

    def _wait_id(self, rid, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                m = json.loads(self.q.get(timeout=3))
            except queue.Empty:
                continue
            if m.get('id') == rid:
                return m
        raise Exception(f'timeout id={rid}')

    def call(self, tool, args, timeout=600):
        self.sid += 1
        rid = self.sid + 100
        self._post({'jsonrpc': '2.0', 'id': rid, 'method': 'tools/call',
                    'params': {'name': tool, 'arguments': args}})
        return self._wait_id(rid, timeout)

    def tools(self):
        self.sid += 1
        rid = self.sid + 100
        self._post({'jsonrpc': '2.0', 'id': rid, 'method': 'tools/list'})
        return self._wait_id(rid, 20)


if __name__ == '__main__':
    c = SSEClient()
    print(json.dumps(c.tools(), ensure_ascii=False)[:3000])
