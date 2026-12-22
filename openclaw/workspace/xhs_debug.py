import requests, json, sys

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://localhost:18080'

s = requests.Session()
r = s.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
endpoint = None
for line in r.iter_lines():
    line = line.decode()
    if line.startswith('data:'):
        endpoint = line[5:].strip()
        break
r.close()
session_id = endpoint.split('session_id=')[1]
print(f'Session: {session_id}', file=sys.stderr)

endpoint_full = f'{MCP_BASE}/messages/?session_id={session_id}'
resp = s.post(endpoint_full, json={
    'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
    'params': {'name': 'crawl_search', 'arguments': {
        'platform': 'xhs',
        'store_type': 'json',
        'keywords': '旅游'
    }}
}, timeout=120)

print(f'Status: {resp.status_code}', file=sys.stderr)
print(f'Headers: {dict(resp.headers)}', file=sys.stderr)
print(f'Raw text (first 500): {resp.text[:500]}', file=sys.stderr)
