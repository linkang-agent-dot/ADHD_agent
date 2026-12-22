#!/usr/bin/env python
"""Fetch XHS travel content via MediaCrawler MCP SSE."""
import urllib.request
import urllib.error
import json
import time
import sys

def sse_get_events(url):
    """Yield SSE events from an SSE endpoint."""
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=120) as r:
        for line in r:
            if not line:
                break
            line = line.decode().strip()
            if line.startswith('data:'):
                yield line[5:].strip()

def main():
    # 1. Get SSE session
    req = urllib.request.Request('http://127.0.0.1:18080/sse')
    endpoint = None
    with urllib.request.urlopen(req, timeout=10) as r:
        for line in r:
            line = line.decode().strip()
            if line.startswith('data:'):
                endpoint = line[5:].strip()
                break

    if not endpoint:
        print('ERROR: Could not get SSE endpoint')
        return

    full_url = f'http://127.0.0.1:18080{endpoint}'
    print(f'Using endpoint: {endpoint}', file=sys.stderr)

    # 2. Submit crawl_search task
    payload = {
        'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
        'params': {
            'name': 'crawl_search',
            'arguments': {
                'platform': 'xhs',
                'store_type': 'json',
                'keywords': '旅游攻略'
            }
        }
    }
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(full_url, data=data, headers={
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        result = r.read().decode()
        print(f'Submit result: {result}', file=sys.stderr)

    # 3. Wait a bit and then collect events
    print('Listening for results...', file=sys.stderr)
    time.sleep(2)

    # 4. Read all events (may need to reconnect with a new GET)
    # The SSE stream is a persistent connection
    all_data = []
    try:
        for event_data in sse_get_events(full_url):
            print(f'RECEIVED EVENT: {event_data[:200]}', file=sys.stderr)
            all_data.append(event_data)
            # Try to parse
            try:
                parsed = json.loads(event_data)
                print(json.dumps(parsed, ensure_ascii=False, indent=2))
            except:
                print(event_data[:500])
    except Exception as e:
        print(f'Stream error: {e}', file=sys.stderr)

if __name__ == '__main__':
    main()
