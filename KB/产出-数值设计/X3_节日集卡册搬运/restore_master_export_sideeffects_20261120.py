"""Undo this fresh WT's unrelated exporter outputs only. No deletion or shared-worktree changes."""
import json
import os
from pathlib import Path
import subprocess
root=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
assert git('branch','--show-current').strip()==b'feature/cardbook-prestige-master-20261120'
assert not git('diff','--cached','--name-only')
feature=set(git('diff','--name-only','277e60170f78f37bee7d3eb047afdad890ed7ebb','HEAD').decode().splitlines())
entries=git('status','--porcelain=v1','-z','--untracked-files=no').decode().split('\0')
restore=[];leave=[]
for entry in entries:
    if not entry:continue
    code,rel=entry[:2],entry[3:]
    generated=rel.startswith(('client/Assets/Res/Config/ProtoGen/','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/'))
    if code==' M' and generated and rel not in feature:restore.append(rel)
    else:leave.append(entry)
subprocess.run(['git','-C',str(root),'restore','--worktree','--',*restore],env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'),check=True)
receipt={'own_unrelated_export_outputs_restored':restore,'other_changes_untouched':leave,'remaining_status':git('status','--porcelain=v1','--untracked-files=all').decode()}
out=Path(__file__).parent/'续册开发_20261120/master-export-sideeffects-restore.json';out.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'restored':len(restore),'other_changes_untouched':leave,'remaining_status':receipt['remaining_status']}))
