import requests, base64, re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
s = requests.Session()
h = {'Accept':'application/json, text/event-stream'}
r1 = s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'t','version':'1.0'}}}, headers=h, timeout=30)
h['Mcp-Session-Id'] = r1.headers.get('Mcp-Session-Id')
s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','method':'notifications/initialized'}, headers=h, timeout=30)
r = s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','id':2,'method':'tools/call','params':{'name':'get_login_qrcode','arguments':{}}}, headers=h, timeout=60)
d = r.json()
for c in d['result']['content']:
    if c.get('type')=='image':
        open(r'C:\ADHD_agent\openclaw\workspace\uploads\xhs_login_qr.png','wb').write(base64.b64decode(c['data']))
        print('saved qr')
    else:
        print(c['text'])
