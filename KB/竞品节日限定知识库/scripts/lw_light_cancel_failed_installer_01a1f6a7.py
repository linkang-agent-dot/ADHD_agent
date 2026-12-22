"""Cancel only our observed pending DXQ installer after its own installation job timed out."""
import base64,json,subprocess
from pathlib import Path
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');entry=json.loads((E/'jobs.json').read_text(encoding='utf-8'))['jobs']['16054'];serial=entry['serial'];assert serial=='DXQBB21C01200250' and not entry['released']
status=json.loads(subprocess.check_output([AWM,'status',entry['job'],'--json'],encoding='utf-8'));assert status['state']=='failed' and status['device']['serial']==serial
devices=json.loads(subprocess.check_output([AWM,'devices','--json'],encoding='utf-8'));device=next(d for d in devices if d['serial']==serial);assert device.get('job') in (None,entry['job'])
# Fresh awm device ui confirmed android:id/button2 Cancel at [364,1394][789,1494].
code='import subprocess,json;subprocess.run(["/Users/tap4fun/bin/adb","-s","DXQBB21C01200250","shell","input","tap","576","1444"],check=True,timeout=10);print("CANCELLED_OWN_PENDING_INSTALLER settings_changed=false mirror_takeover=false")'
encoded=base64.b64encode(code.encode()).decode();bootstrap='import base64;exec(base64.b64decode("'+encoded+'"))'
result=subprocess.run([AWM,'run','--no-source','--worker','mac13','--timeout','1m','--detach','--','python3','-c',bootstrap],capture_output=True,text=True,encoding='utf-8',errors='replace');(E/'cancel_failed_installer_submit.txt').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8');print(result.stdout);print(result.stderr);raise SystemExit(result.returncode)
