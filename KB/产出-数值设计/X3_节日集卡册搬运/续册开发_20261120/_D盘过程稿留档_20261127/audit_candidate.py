"""Create an unreferenced merge-tree object for exact pre-commit official checks."""
from pathlib import Path
import json, os, subprocess, sys
root=Path(__file__).parent; name=sys.argv[1]; c=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts'][name]
w=Path(c['worktree']); out=root/name; tools=Path(r'C:\ADHD_agent\KB\方法论\tools')
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
def git(*a,input=None): return subprocess.check_output(['git','-C',str(w),*a],input=input,env=env).decode().strip()
assert not git('diff','--name-only') and not git('diff','--name-only','--diff-filter=U')
tree=git('write-tree')
candidate=git('commit-tree',tree,'-p',c['ours'],'-p',c['target'],input=b'Pre-commit audit object only: handbook + Prestige three-way merge\n')
(out/'candidate.json').write_text(json.dumps({'candidate':candidate,'tree':tree,'branch_head_unchanged':git('rev-parse','HEAD')==c['ours']},indent=2),encoding='utf-8')
jobs=[('pre-push',[str(w/'gdconfig/scripts/pre_push_check.py'),'--dry-run',candidate,c['target']]),
('threeway',[str(tools/'x3_merge_tsv_threeway_audit.py'),candidate,'--repo',str(w),'--all']),
('value',[str(tools/'x3_merge_valueaudit.py'),candidate,'--repo',str(w),'--max-report','80']),
('assets',[str(tools/'x3_merge_asset_loss_check.py'),candidate,'--list']),
('group-key',[str(tools/'x3_group_key_collision_scan.py'),'--repo',str(w),'--ref',candidate]),
('new-id',[str(tools/'x3_new_id_collision_check.py'),'--repo',str(w),'--src',candidate,'--dst',c['target']])]
results=[]
for label,args in jobs:
    with (out/(label+'.log')).open('w',encoding='utf-8') as f:
        p=subprocess.run([sys.executable,'-X','utf8',*args],cwd=w,env=env,stdout=f,stderr=subprocess.STDOUT)
    results.append({'check':label,'exit':p.returncode});print(name,label,p.returncode,flush=True)
(out/'candidate-audits.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('Candidate',candidate,'branch unchanged')
