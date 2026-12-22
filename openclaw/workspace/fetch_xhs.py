import urllib.request
import urllib.error
import json
import time
import threading
import sys

results = []
session_id = None
endpoint = None

def listen_sse():
    global endpoint, session_id
    while endpoint is None:
        time.sleep(0.5)
    url = f'http://127.0.0.1:18080{endpoint}'
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            for line in r:
                line = line.decode().strip()
                if line.startswith('data:'):
                    results.append(line[5:].strip())
    except Exception as e:
        print(f'SSE listen error: {e}', file=sys.stderr)

# Step 1: Get SSE endpoint
req = urllib.request.Request('http://127.0.0.1:18080/sse')
with urllib.request.urlopen(req, timeout=10) as r:
    for line in r:
        line = line.decode().strip()
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            print(f'Got endpoint: {endpoint}', file=sys.stderr)
            break

# Step 2: Start listening in background
t = threading.Thread(target=listen_sse)
t.start()

# Step 3: Call crawl_search
time.sleep(1)
url = f'http://127.0.0.1:18080{endpoint}'
payload = {
    'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
    'params': {'name': 'crawl_search', 'arguments': {
        'platform': 'xhs', 'store_type': 'json', 'keywords': '旅游攻略'
    }}
}
data = json.dumps(payload).encode()
req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
with urllib.request.urlopen(req, timeout=30) as r:
    resp = r.read().decode()
    print(f'Tool call response: {resp}', file=sys.stderr)

# Step 4: Wait for result
t.join(timeout=120)
for r in results:
    print(r)
