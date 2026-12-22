import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
root=Path(r'D:\X3PrestigeRuntime_20261120');main=Path(r'C:\x3-project')
manifest=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
plan=json.loads((root/'source-overlay-plan.json').read_text(encoding='utf-8'));assert not plan['conflicts']
assert json.loads((root/'restore-files-receipt.json').read_text())['status_exact']
assert subprocess.check_output(['git','-C',str(main),'status','--porcelain=v1','-z','--untracked-files=all'],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))==(root/'status-original.bin').read_bytes()
for rel in plan['prepared']:
    p=main/rel;old=manifest[rel];assert p.exists()==old['exists']
    if p.exists():assert hashlib.sha256(p.read_bytes()).hexdigest()==old['sha256'],rel
assert not (root/'overlay-applied-v1.json').exists()
shutil.copyfile(root/'overlay-applied.json',root/'overlay-applied-v1.json')
for rel in plan['prepared']:
    p=main/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/'overlay'/rel,p)
(root/'overlay-applied.json').write_text(json.dumps(plan['prepared'],ensure_ascii=False,indent=2),encoding='utf-8')
print('Applied source v2; original first-session backup/HEAD/index/prefs untouched.')
