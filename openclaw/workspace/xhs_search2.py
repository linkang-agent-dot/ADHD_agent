#!/usr/bin/env python
"""Direct search via MediaCrawler MCP SSE"""
import requests, json, time, sys, threading, queue

sys.stdout.reconfigure(encoding='utf-8')

# 1. Get session via SSE
q = queue.Queue()
def listen():
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            break
    r.close()
    q.put(endpoint)

t = threading.Thread(target=listen)
t.start()
t.join(timeout=10)
endpoint = q.get()
print(f'Endpoint: {endpoint}', flush=True)
session_id = endpoint.split('session_id=')[1] if endpoint else None

# 2. Send search request
search_url = f'http://127.0.0.1:18080{endpoint}'
r2 = requests.post(search_url, json={
    'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
    'params': {'name': 'crawl_search', 'arguments': {
        'platform': 'xhs',
        'store_type': 'json',
        'keywords': '旅游攻略'
    }}
}, timeout=5)
print(f'Search sent: {r2.status_code}', flush=True)

# 3. Listen for results
results_url = f'http://127.0.0.1:18080/messages/?session_id={session_id}'
print(f'Listening on: {results_url}', flush=True)

collected = []
start = time.time()
req = requests.get(results_url, stream=True, timeout=120)
for line in req.iter_lines():
    elapsed = time.time() - start
    if elapsed > 110:
        print('Timeout, breaking', flush=True)
        break
    line = line.decode()
    if line.startswith('event:'):
        event_type = line[6:].strip()
        print(f'Event: {event_type} at {elapsed:.1f}s', flush=True)
    elif line.startswith('data:'):
        raw = line[5:].strip()
        if raw:
            try:
                d = json.loads(raw)
                text = d.get('data', d.get('content', ''))
                if isinstance(text, str) and len(text) > 10:
                    print(f'Got data: {text[:200]}', flush=True)
                    collected.append(text)
            except:
                pass
req.close()
print(f'Done. Collected {len(collected)} items', flush=True)
