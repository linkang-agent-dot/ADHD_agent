import requests, json, sys

def search_xhs(keywords):
    # 1. Connect SSE to get session_id
    r = requests.get('http://127.0.0.1:18080/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode('utf-8')
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            break
    r.close()
    if not endpoint:
        print('Failed to get SSE endpoint')
        return

    # 2. Call crawl_search
    resp = requests.post(f'http://127.0.0.1:18080{endpoint}', json={
        'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
        'params': {'name': 'crawl_search', 'arguments': {
            'platform': 'xhs',
            'store_type': 'json',
            'keywords': keywords
        }}
    })
    print('Search response:', resp.text[:2000])

if __name__ == '__main__':
    search_xhs('旅游攻略')
