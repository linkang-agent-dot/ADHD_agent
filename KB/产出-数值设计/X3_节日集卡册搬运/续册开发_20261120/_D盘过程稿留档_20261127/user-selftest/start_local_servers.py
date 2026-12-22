import json,subprocess,sys,time
from datetime import datetime
from pathlib import Path
root=Path(__file__).parent
tag=sys.argv[1] if len(sys.argv)>1 else 'test'
assert tag in ['test','original-restored']
saved=json.loads((root/'process-baseline-private.json').read_text(encoding='utf-8'))
receipt={'at':datetime.now().isoformat(),'mode':tag,'servers':{}}
for name in ['GameServer.exe','MapServer.exe']:
    old=next(p for p in saved if p['name']==name)
    short=name.replace('Server.exe','').lower()
    out=root/f'{tag}-{short}.stdout.log';err=root/f'{tag}-{short}.stderr.log'
    assert not out.exists() and not err.exists()
    with out.open('w',encoding='utf-8') as f,err.open('w',encoding='utf-8') as e:
        p=subprocess.Popen(old['cmdline'],cwd=old['cwd'],stdin=subprocess.DEVNULL,stdout=f,stderr=e,creationflags=subprocess.CREATE_NO_WINDOW)
    deadline=time.time()+90
    while time.time()<deadline:
        text=out.read_text(encoding='utf-8',errors='replace')
        if 'Server Start Success' in text:break
        if p.poll() is not None:raise RuntimeError((name,p.returncode,str(err)))
        if any(x in text for x in ['Server Start Failed','InvalidProtocolBufferException','ReflectionTypeLoadException']):raise RuntimeError((name,str(out)))
        time.sleep(2)
    else:raise RuntimeError((name,'90s without startup marker'))
    receipt['servers'][name]={'pid':p.pid,'command':old['cmdline'],'cwd':old['cwd'],'success':True,'stdout':str(out),'stderr':str(err)}
    (root/f'{tag}-start-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(name,p.pid,'Server Start Success',flush=True)
