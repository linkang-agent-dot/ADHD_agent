from pathlib import Path
from datetime import datetime
import json,os,shutil,subprocess
root=Path(__file__).parent;out=root/'master-refresh-1933';out.mkdir(exist_ok=True);(out/'master').mkdir(exist_ok=True)
w=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8',GIT_LFS_SKIP_SMUDGE='1')
def git(*a):return subprocess.check_output(['git','-C',str(w),*a],env=env).decode().strip()
assert git('branch','--show-current')=='feature/cardbook-prestige-master-20261120'
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
assert not git('status','--porcelain=v1','--untracked-files=no')
assert git('config','--get','merge.tsv3way.driver')
ours=git('rev-parse','HEAD');target=git('rev-parse','origin/master');base=git('merge-base',ours,target)
assert ours=='329fe265f281c09153543b3354af26070d9ed759' and target=='1cf97a72aa8'+target[11:]
c={'worktree':str(w),'branch':'feature/cardbook-prestige-master-20261120','target_branch':'master','ours':ours,'target':target,'base':base,'mr':{'iid':5957}}
(out/'context-before.json').write_text(json.dumps({'at':datetime.now().isoformat(),'contexts':{'master':c}},indent=2),encoding='utf-8')
for name in ['stage_caches.py','audit_worktree.py','audit_candidate.py','commit_merges.py','push_verify.py','classify_group_scan.py']:
    assert not (out/name).exists();shutil.copyfile(root/name,out/name)
subprocess.run(['git','-C',str(w),'branch','backup/cardbook-prestige-master-before-refresh1933-20261120',ours],check=True,env=env)
with (out/'master/merge.log').open('w',encoding='utf-8') as f:p=subprocess.run(['git','-C',str(w),'merge','--no-ff','--no-commit',target],stdout=f,stderr=subprocess.STDOUT,env=env)
unmerged=git('diff','--name-only','--diff-filter=U').splitlines()
assert p.returncode in [0,1]
assert all(x.startswith('client/Assets/Res/Config/ProtoGen/') for x in unmerged),unmerged
assert git('rev-parse','MERGE_HEAD')==target
(out/'merge-result.json').write_text(json.dumps({'exit':p.returncode,'unmerged':unmerged,'code_and_tsv_auto_merged':True,'scope':'new target added visit/story UI and4text keys; no CardBook code changes'},indent=2),encoding='utf-8')
print(json.dumps({'ours':ours,'target':target,'base':base,'unmerged_count':len(unmerged),'code_tsv_conflicts':0}))
