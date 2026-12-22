"""Remove only a proven, originally absent temporary test install; no UI or cache cleanup."""
import json, os, re, subprocess
from pathlib import Path

proof=json.loads(Path('origin-proof.json').read_text(encoding='utf-8'))
pkg=proof['package']; serial=proof['serial']
assert pkg in {'com.readygo.barrel.gp','com.readygo.dark.gp'}
assert os.environ['ANDROID_SERIAL']==serial
assert proof['original_absent'] is True and proof['install_success'] is True
out=Path('out'); out.mkdir(exist_ok=True)
adb=[os.environ['AWM_ADB'],'-s',serial]
def ancestry():
    chain=[]; pid=os.getpid()
    for _ in range(10):
        if pid<=1: break
        chain.append(pid)
        pid=int(subprocess.check_output(['ps','-o','ppid=','-p',str(pid)]).strip())
    return tuple(chain)
initial=ancestry()
def call(*args,check=True):
    assert ancestry()==initial,'Worker ancestry changed; stop access'
    p=subprocess.run(adb+list(args),capture_output=True,timeout=35)
    if check: assert p.returncode==0,'ADB command failed'
    return p.returncode,p.stdout.decode('utf-8',errors='replace')
def packages():
    _,raw=call('shell','pm','list','packages')
    return sorted(s for s in raw.splitlines() if s.startswith('package:'))
_,raw=call('shell','dumpsys','package',pkg)
owner={}
for key,pattern in {'versionCode':r'\bversionCode=(\d+)','versionName':r'\bversionName=(\S+)','firstInstallTime':r'firstInstallTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)','lastUpdateTime':r'lastUpdateTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)'}.items():
    m=re.search(pattern,raw); assert m,key
    owner[key]=int(m[1]) if key=='versionCode' else m[1]
    assert owner[key]==proof[key],f'{key} changed; no cleanup'
_,zone=call('shell','date','+%z'); owner['zone']=zone.strip()
assert owner['zone']==proof['zone']
before=packages()
assert 'package:'+pkg in before
(out/'ownership.json').write_text(json.dumps({'proof':proof,'live':owner,'exact_identity_verified':True},indent=2),encoding='utf-8')
call('shell','am','force-stop',pkg)
code,result=call('uninstall',pkg,check=False)
_,paths=call('shell','pm','path',pkg,check=False)
after=packages()
receipt={'package':pkg,'serial':serial,'original_job':proof['original_job'],'exact_identity_verified':True,'uninstall_exit':code,'uninstall_success':'Success' in result,'package_paths_after':[s for s in paths.splitlines() if s.startswith('package:')],'other_packages_unchanged':[s for s in before if s!='package:'+pkg]==after}
(out/'owned_cleanup.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
assert code==0 and receipt['uninstall_success'] and not receipt['package_paths_after'] and receipt['other_packages_unchanged']
print(json.dumps(receipt))
