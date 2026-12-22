import http.client,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from session_runtime import ROOT,call,save
version_file=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'version.cs')
deadline=time.monotonic()+48;last=None;count=0
while time.monotonic()<deadline:
    try:
        conn=http.client.HTTPConnection('127.0.0.1',21891,timeout=5);conn.request('POST','/invoke',json.dumps({'type':'UnityEditor.EditorApplication, UnityEditor','member':'isCompiling','kind':'get'}),{'Content-Type':'application/json','Connection':'close'});r=json.loads(conn.getresponse().read());conn.close()
        if r.get('ok') and r.get('result') is False:
            last=call(version_file.read_text(encoding='utf-8'),'version-restore-latest' if len(sys.argv)>1 else 'version-latest')
            if isinstance(last,str) and last.startswith('READY'):count+=1
            else:count=0
            if count>=2:break
        else:last=r;count=0
    except (OSError,AssertionError,ValueError,http.client.HTTPException) as e:last=str(e);count=0
    time.sleep(3)
save('restore-readiness.json' if len(sys.argv)>1 else 'compile-readiness.json',{'ready':count>=2,'last':last,'consecutive':count});print(json.dumps({'ready':count>=2,'last':last},ensure_ascii=False))
