import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

s = requests.Session()
hdrs = {'Accept': 'application/json, text/event-stream'}
r1 = s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}}, headers=hdrs, timeout=30)
print('init status', r1.status_code)
sid = r1.headers.get('Mcp-Session-Id')
print('session', sid)
hdrs['Mcp-Session-Id'] = sid
s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','method':'notifications/initialized'}, headers=hdrs, timeout=30)

def call(name, args, timeout=180):
    resp = s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':name,'arguments':args}}, headers=hdrs, timeout=timeout)
    t = resp.text
    try:
        return json.loads(t)
    except Exception:
        return {'raw': t[:2000]}

r = call('check_login_status', {})
print('LOGIN:', json.dumps(r, ensure_ascii=False)[:800])

r = call('search_feeds', {'keyword': '旅游'})
print('SEARCH:', json.dumps(r, ensure_ascii=False)[:3000])
