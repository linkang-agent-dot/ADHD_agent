import json,time,urllib.request
from pathlib import Path
root=Path(__file__).parent;deadline=time.time()+600;consecutive=0;last=None
while time.time()<deadline:
    try:
        payload={'type':'UnityEditor.EditorApplication','member':'isCompiling','kind':'get'}
        req=urllib.request.Request('http://127.0.0.1:21891/invoke',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=8) as response:r=json.load(response)
        state=r['result'] if r.get('ok') else 'error'
        consecutive=consecutive+1 if state is False else 0
        if state!=last:print('compiling',state,flush=True);last=state
        if consecutive>=2:
            (root/'editor-compile-idle.json').write_text(json.dumps({'compiling':False,'two_successive_reads':True,'at':time.time()}),encoding='utf-8')
            break
    except Exception as ex:
        consecutive=0;print(type(ex).__name__,flush=True)
    time.sleep(5)
else:raise TimeoutError('Editor compile not settled in 600s; inspect actual log')
