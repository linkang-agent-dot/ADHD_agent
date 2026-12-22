import json,time,urllib.request
from pathlib import Path
out=Path(__file__).parent/'ready.json'
end=time.monotonic()+50
last={}
while time.monotonic()<end:
    try:
        body=json.dumps({'type':'UnityEditor.EditorApplication','member':'isCompiling','kind':'get'}).encode()
        req=urllib.request.Request('http://127.0.0.1:21891/invoke',data=body,headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=3) as r:last=json.load(r)
        if last.get('ok') and last.get('result') is False:break
    except OSError as e:last={'waiting':type(e).__name__}
    time.sleep(2)
out.write_text(json.dumps(last,ensure_ascii=False),encoding='utf-8')
print(json.dumps(last,ensure_ascii=False))
