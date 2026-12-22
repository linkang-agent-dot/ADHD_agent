from pathlib import Path
import json, os, subprocess, sys, time, winreg
root=Path(__file__).parent; name=sys.argv[1]
c=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts'][name]
receipt=json.loads((root/name/'commit-receipt.json').read_text(encoding='utf-8'))
w=Path(c['worktree']); sha=receipt['head']
def git(*a): return subprocess.check_output(['git','-C',str(w),*a]).decode().strip()
assert git('branch','--show-current')==c['branch'] and git('rev-parse','HEAD')==sha
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
if '--read-only' not in sys.argv:
    with (root/name/'push.log').open('w',encoding='utf-8') as log:
        p=subprocess.run(['git','-C',str(w),'push','origin','HEAD:refs/heads/'+c['branch']],env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8'),stdout=log,stderr=subprocess.STDOUT)
    assert p.returncode==0,('Push failed; inspect log; never bypass',p.returncode)
remote=git('ls-remote','--heads','origin','refs/heads/'+c['branch']).split()[0]
assert remote==sha,(remote,sha)
assert not git('log','origin/'+c['branch']+'..HEAD','--oneline')
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key: os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(key,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
mr=gitlab_mr._req('GET',gitlab_mr.API+'/projects/2859/merge_requests/'+str(c['mr']['iid'])+'?with_merge_status_recheck=true')
for _ in range(10):
    if mr['sha']==sha: break
    time.sleep(2)
    mr=gitlab_mr._req('GET',gitlab_mr.API+'/projects/2859/merge_requests/'+str(c['mr']['iid']))
assert mr['sha']==sha and mr['state']=='opened' and mr['draft']
result={'local_sha':sha,'ls_remote_sha':remote,'ahead_commits':0,'mr':{k:mr.get(k) for k in ['iid','sha','draft','state','has_conflicts','merge_status','detailed_merge_status','web_url','target_branch']}}
(root/name/'push-receipt.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
