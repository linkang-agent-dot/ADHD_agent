import requests, os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
s=requests.Session(); hdrs={'Accept':'application/json, text/event-stream'}
r1=s.post('http://localhost:18060/mcp',json={'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'t','version':'1'}}},headers=hdrs,timeout=20)
hdrs['Mcp-Session-Id']=r1.headers['Mcp-Session-Id']
s.post('http://localhost:18060/mcp',json={'jsonrpc':'2.0','method':'notifications/initialized'},headers=hdrs,timeout=20)
r=s.post('http://localhost:18060/mcp',json={'jsonrpc':'2.0','id':9,'method':'tools/call','params':{'name':'get_login_qrcode','arguments':{}}},headers=hdrs,timeout=30)
d=json.loads(r.text)
for c in d['result']['content']:
    if c.get('type')=='image':
        import base64
        open(r'C:\ADHD_agent\openclaw\workspace\uploads\xhs_qrcode.png','wb').write(base64.b64decode(c['data']))
        print('QR SAVED')
    else: print(c.get('text'))
