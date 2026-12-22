#!/usr/bin/env python
"""MediaCrawler MCP direct search - SSE mode"""
import requests, json, threading, queue, time, sys
sys.stdout.reconfigure(encoding='utf-8')

results = queue.Queue()

def read_sse(url):
    r = requests.get(url, stream=True, timeout=30)
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            results.put(('data', line[5:].strip()))
        elif line.startswith('event:'):
            results.put(('event', line[6:].strip()))

# Step 1: connect SSE
sse_url = 'http://127.0.0.1:18080/sse'
t = threading.Thread(target=read_sse, args=(sse_url,), daemon=True)
t.start()

endpoint = results.get(timeout=10)[1]
print(f'Endpoint: {endpoint}', flush=True)
msg_url = f'http://127.0.0.1:18080{endpoint}'

# Step 2: initialize
requests.post(msg_url, json={
    'jsonrpc':'2.0','id':1,'method':'initialize',
    'params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}
}, timeout=10)

# consume init response
results.get(timeout=10)

# consume initialized ack
requests.post(msg_url, json={'jsonrpc':'2.0','method':'notifications/initialized'}, timeout=5)

# Step 3: send crawl_search
print('Sending crawl_search...', flush=True)
requests.post(msg_url, json={
    'jsonrpc':'2.0','id':2,'method':'tools/call',
    'params':{'name':'crawl_search','arguments':{
        'platform':'xhs','store_type':'json','keywords':'旅游攻略'
    }}
}, timeout=10)
print('Search sent, waiting for results...', flush=True)

# Step 4: collect results for up to 90s
start = time.time()
found_count = 0
while time.time() - start < 90:
    try:
        etype, data = results.get(timeout=5)
        if etype == 'event':
            print(f'Event: {data}', flush=True)
        elif etype == 'data' and data:
            try:
                d = json.loads(data)
                content = d.get('result', {}).get('content', [])
                for item in content:
                    text = item.get('text', '')
                    parsed = json.loads(text)
                    feeds = parsed.get('feeds', [])
                    count = len(feeds)
                    print(f'Got {count} feeds!', flush=True)
                    # save to file
                    with open(r'C:\Users\linkang\.openclaw\workspace\xhs_fresh.json', 'w', encoding='utf-8') as f:
                        json.dump({'feeds': feeds}, f, ensure_ascii=False, indent=2)
                    print(f'Saved to xhs_fresh.json', flush=True)
                    found_count = count
                    start = 999  # break outer
            except:
                pass
    except:
        pass
    if found_count > 0:
        break

if found_count == 0:
    print('No feeds found in 90s', flush=True)
else:
    print(f'Done, {found_count} feeds collected', flush=True)
