"""Read public package identity only; never launch, uninstall, clear, or inspect account UI."""
import argparse,json,os,re,subprocess
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--proof',type=Path,required=True);ap.add_argument('--tag',required=True);a=ap.parse_args()
assert re.fullmatch('owned_probe_[a-f0-9]{12}',a.tag)
proof=json.loads(a.proof.read_text(encoding='utf-8'))
assert proof['package']=='com.phs.global' and proof['serial']=='R5CR30YEZ2F'
assert proof['original_absent'] is True and proof['install_success'] is True
assert os.environ['ANDROID_SERIAL']==proof['serial']
adb=[os.environ['AWM_ADB'],'-s',proof['serial']]
def ancestry():
    pid=os.getpid();chain=[]
    for _ in range(10):
        if pid<=1:break
        chain.append(pid);pid=int(subprocess.check_output(['ps','-o','ppid=','-p',str(pid)]).strip())
    return tuple(chain)
initial=ancestry()
def call(*args):
    assert ancestry()==initial,'Worker ancestry changed; stop device access'
    r=subprocess.run(adb+list(args),capture_output=True,timeout=35)
    return r.returncode,r.stdout.decode('utf-8',errors='replace')
pkg=proof['package'];_,paths=call('shell','pm','path',pkg)
installed=any(line.startswith('package:') for line in paths.splitlines())
record={'checked_at_utc':datetime.now().astimezone().isoformat(),'serial':proof['serial'],'package':pkg,'origin_job':proof['origin_job'],'installed':installed,'read_only':True,'no_game_launch_ui_or_mutation':True}
if installed:
    code,info=call('shell','dumpsys','package',pkg);assert code==0
    fields={}
    for key,pattern in [('versionCode',r'\bversionCode=(\d+)'),('firstInstallTime',r'\bfirstInstallTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)'),('lastUpdateTime',r'\blastUpdateTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)')]:
        m=re.search(pattern,info);fields[key]=int(m[1]) if m and key=='versionCode' else m[1] if m else None
    _,zone=call('shell','date','+%z');fields['zone']=zone.strip()
    matches=(fields['versionCode']==proof['versionCode'] and fields['firstInstallTime']==proof['expected_firstInstallTime'] and fields['lastUpdateTime']==proof['expected_lastUpdateTime'] and fields['zone']==proof['expected_zone'])
    start=datetime.fromisoformat(proof['install_window_start_utc']);end=datetime.fromisoformat(proof['install_window_end_utc'])
    within=matches and all(start<=datetime.strptime(fields[k]+fields['zone'],'%Y-%m-%d %H:%M:%S%z')<=end for k in ['firstInstallTime','lastUpdateTime'])
    record.update(fields,identity_matches_origin=bool(matches and within),within_original_install_window=bool(within))
else:record['identity_matches_origin']=False
code,df=call('shell','df','-k','/data')
if code==0:
    rows=[s.split() for s in df.splitlines() if s.startswith('/')]
    if rows and len(rows[-1])>=4 and rows[-1][3].isdigit():record['data_available_bytes']=int(rows[-1][3])*1024
out=Path('out')/a.tag;out.mkdir(parents=True,exist_ok=True)
(out/'identity.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=False))
