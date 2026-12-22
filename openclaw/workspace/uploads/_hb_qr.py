import requests, json, sys, io, base64
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
s = requests.Session()
hdrs = {'Accept':'application/json, text/event-stream'}
r1 = s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'openclaw','version':'1.0'}}}, headers=hdrs, timeout=20)
hdrs['Mcp-Session-Id'] = r1.headers['Mcp-Session-Id']
s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','method':'notifications/initialized'}, headers=hdrs, timeout=20)
resp = s.post('http://localhost:18060/mcp', json={'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'get_login_qrcode','arguments':{}}}, headers=hdrs, timeout=30)
t = resp.text
print(t[:300])
try:
    d = json.loads(t)
    txt = d['result']['content'][0]['text']
    print('TEXTLEN', len(txt))
    print(txt[:200])
except Exception as e:
    print('parse err', e)
