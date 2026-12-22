"""Stage a device read-only check after AWM abandons this owner's expired install."""
import json
from pathlib import Path
P=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/诊断输入/dby_failed_install_cleanup')
assert not P.exists()
P.mkdir(parents=True)
(P/'check.py').write_text('''import os,json,subprocess
from pathlib import Path
serial=os.environ['ANDROID_SERIAL'];assert serial=='DXQBB21C01200250'
p=subprocess.run([os.environ['AWM_ADB'],'-s',serial,'shell','pm','path','com.tap4fun.ssoriginal'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30)
present=p.stdout.strip().startswith('package:')
receipt={'serial':serial,'job':os.environ.get('AWM_JOB_ID'),'package':'com.tap4fun.ssoriginal','viewer_present_after':present,'pm_stdout':p.stdout,'pm_stderr':p.stderr,'pm_returncode':p.returncode,'uninstall':None,'scope':'Read-only pm path. Failed install never reached installed=True; do not claim uninstall Success. AWM starts job by abandoning prior stale install sessions.'}
Path('out').mkdir();Path('out/receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt),flush=True)
assert not present,'Unexpected installed package; retain lease and investigate rather than remove a preexisting app'
''',encoding='utf-8')
print(json.dumps({'input':str(P)}))
