"""Read only public installation identity. Never launch, capture or mutate apps."""
import argparse,hashlib,json,os,re,subprocess
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--origin',type=Path,required=True);ap.add_argument('--tag',required=True);a=ap.parse_args()
assert re.fullmatch(r'fx_probe_[a-f0-9]{12}',a.tag)
origin_bytes=a.origin.read_bytes();origin=json.loads(origin_bytes)
assert origin['original_absent'] is True and origin['install_success'] is True
assert os.environ['ANDROID_SERIAL']==origin['serial']
assert origin['package']=='com.phs.global' and origin['versionCode']==108
adb=[os.environ['AWM_ADB'],'-s',origin['serial']]
def call(*args):return subprocess.run(adb+list(args),capture_output=True,timeout=35)
pm=call('shell','pm','path',origin['package'])
installed=any(x.startswith(b'package:') for x in pm.stdout.splitlines())
row={'at':datetime.now().astimezone().isoformat(),'job':os.environ['AWM_JOB_ID'],
    'serial':origin['serial'],'package':origin['package'],'installed':installed,
    'origin_job':origin['job'],'origin_receipt_sha256':hashlib.sha256(origin_bytes).hexdigest(),
    'read_only':True,'game_launched':False,'screen_captured':False,'identity_matches_origin':False}
if installed:
    r=call('shell','dumpsys','package',origin['package']);assert r.returncode==0
    info=r.stdout.decode('utf-8',errors='replace');actual={}
    for name,pattern in [('versionCode',r'\bversionCode=(\d+)'),
        ('firstInstallTime',r'\bfirstInstallTime=([^\r\n]+)'),('lastUpdateTime',r'\blastUpdateTime=([^\r\n]+)')]:
        match=re.search(pattern,info);assert match,name
        actual[name]=int(match[1]) if name=='versionCode' else match[1].strip()
    row['actual']=actual
    row['identity_matches_origin']=all(actual[k]==origin[k] for k in actual)
out=Path('out')/a.tag;out.mkdir(parents=True,exist_ok=True)
(out/'identity.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(row,ensure_ascii=False),flush=True)
