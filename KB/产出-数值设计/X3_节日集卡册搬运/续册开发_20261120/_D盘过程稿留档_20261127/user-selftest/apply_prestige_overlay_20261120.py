import hashlib
import json
import os
from pathlib import Path
import psutil
import shutil
import subprocess
root=Path(r'D:\X3PrestigeMerge_Handbook_20261120\user-selftest');main=Path(r'C:\x3-project')
def git(*args):return subprocess.check_output(['git','-c','lfs.storage=D:/x3-lfs-cardbook-20261120','-C',str(main),*args],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
assert git('status','--porcelain=v1','-z','--untracked-files=all')==(root/'status-original.bin').read_bytes(),'Main status changed since claim'
assert not (root/'overlay-applied.json').exists()
plan=json.loads((root/'source-overlay-plan.json').read_text(encoding='utf-8'));assert not plan['conflicts']
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
extra=['client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs']
extra += [p.relative_to(main).as_posix() for p in (main/'.githooks').glob('*') if p.is_file()]
for rel in extra:
    if rel not in baseline:
        path=main/rel;dest=root/'original'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
        baseline[rel]={'exists':True,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'size':path.stat().st_size}
(root/'file-baseline.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2),encoding='utf-8')
processes=[]
for p in psutil.process_iter(['pid','name','exe','cmdline','cwd']):
    if p.info['name'] in ['GameServer.exe','MapServer.exe','CenterServer.exe','Unity.exe']:processes.append(p.info)
(root/'process-baseline-private.json').write_text(json.dumps(processes,ensure_ascii=False,indent=2),encoding='utf-8')
for rel,item in plan['prepared'].items():
    path=main/rel;old=baseline[rel];assert path.exists()==old['exists']
    if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==old['sha256'],rel
for rel in plan['prepared']:
    dest=main/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/'overlay'/rel,dest)
(root/'overlay-applied.json').write_text(json.dumps(plan['prepared'],ensure_ascii=False,indent=2),encoding='utf-8')
print('Atomic prepared source overlay written:',len(plan['prepared']))
