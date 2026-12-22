import json,time,urllib.request
from pathlib import Path
root=Path(__file__).parent; results=[]
for label,url,payload in [('ping','http://127.0.0.1:21891/ping',None),('editor-read','http://127.0.0.1:21891/invoke',{'type':'UnityEditor.EditorApplication','member':'isPlaying','kind':'get'})]:
    start=time.time()
    try:
        req=urllib.request.Request(url,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=5) as response: value=json.load(response)
        results.append({'label':label,'seconds':time.time()-start,'response':value})
    except Exception as ex: results.append({'label':label,'seconds':time.time()-start,'error':type(ex).__name__+': '+str(ex)})
(root/'bridge-diagnostic.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results))
