import requests, json, sys, os, urllib.request

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

MCP_BASE = 'http://localhost:18080'
UPLOAD_DIR = r'C:\Users\linkang\.openclaw\workspace\uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

def init_mcp():
    s = requests.Session()
    r = s.get(f'{MCP_BASE}/sse', stream=True, timeout=10)
    endpoint = None
    for line in r.iter_lines():
        line = line.decode()
        if line.startswith('data:'):
            endpoint = line[5:].strip()
            break
    r.close()
    if not endpoint:
        raise Exception('无法获取 MCP session_id')
    session_id = endpoint.split('session_id=')[1]
    print(f'Session: {session_id}', file=sys.stderr)
    return s, session_id

def call_mcp(s, session_id, tool_name, arguments, timeout=120):
    endpoint = f'{MCP_BASE}/messages/?session_id={session_id}'
    resp = s.post(endpoint, json={
        'jsonrpc': '2.0', 'id': 99, 'method': 'tools/call',
        'params': {'name': tool_name, 'arguments': arguments}
    }, timeout=timeout)
    result = resp.json()
    print(f'Result keys: {list(result.keys())}', file=sys.stderr)
    if 'result' in result:
        content = result['result'].get('content', [])
        print(f'Content length: {len(content)}', file=sys.stderr)
        if content:
            text = content[0].get('text', '')
            print(f'Text preview: {text[:200]}', file=sys.stderr)
            return json.loads(text)
    return {}

s, session_id = init_mcp()

print('Testing crawl_search...', file=sys.stderr)
raw = call_mcp(s, session_id, 'crawl_search', {
    'platform': 'xhs',
    'store_type': 'json',
    'keywords': '旅游'
})
print(f'Got {len(raw.get("items", []))} items', file=sys.stderr)
