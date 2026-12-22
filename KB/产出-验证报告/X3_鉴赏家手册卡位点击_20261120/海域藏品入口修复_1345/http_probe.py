import json,time,urllib.request
for path,body in [('/ping',{}),('/invoke',{'type':'UnityEditor.EditorApplication, UnityEditor','member':'isCompiling','kind':'get'})]:
    t=time.monotonic()
    try:
        req=urllib.request.Request('http://127.0.0.1:21891'+path,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Connection':'close'})
        with urllib.request.urlopen(req,timeout=8) as r:
            print(path,r.status,dict(r.headers),r.read().decode()[:700],round(time.monotonic()-t,2),flush=True)
    except Exception as e:print(path,type(e).__name__,str(e),round(time.monotonic()-t,2),flush=True)
