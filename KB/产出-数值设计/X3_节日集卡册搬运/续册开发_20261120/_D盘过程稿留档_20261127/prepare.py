from pathlib import Path
from datetime import datetime
import hashlib,json,os,subprocess,sys,winreg
ROOT=Path(__file__).parent
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import gitlab_mr
identity=gitlab_mr._req('GET',gitlab_mr.API+'/user');assert identity.get('id')
def git(w,*args):return subprocess.check_output(['git','-C',str(w),*args],env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1',GIT_OPTIONAL_LOCKS='0')).decode('utf-8').strip()
contexts={}
for label,folder,branch,target,iid in [('df','cardbook-prestige-20261120','feature/cardbook-prestige-20261120','dev_festival',5948),('master','cardbook-prestige-master-20261120','feature/cardbook-prestige-master-20261120','master',5957)]:
    w=Path(r'D:\X3Worktrees')/folder
    assert git(w,'branch','--show-current')==branch
    assert not git(w,'diff','--name-only') and not git(w,'diff','--cached','--name-only') and not git(w,'diff','--name-only','--diff-filter=U')
    assert git(w,'config','--get','merge.tsv3way.driver')
    assert git(w,'config','--get','lfs.storage').replace('\\','/').casefold()=='d:/x3-lfs-cardbook-20261120'
    head=git(w,'rev-parse','HEAD');remote=git(w,'rev-parse','origin/'+branch)
    assert head==remote,(head,remote)
    mr=gitlab_mr._req('GET',gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid))
    assert mr['sha']==head
    tip=git(w,'rev-parse','origin/'+target);base=git(w,'merge-base',head,tip)
    ctx={'worktree':str(w),'branch':branch,'target_branch':target,'ours':head,'target':tip,'base':base,'mr':{k:mr.get(k) for k in ['iid','state','draft','sha','has_conflicts','merge_status','detailed_merge_status','web_url','target_branch']},'tracked_clean':True,'untracked':git(w,'ls-files','--others','--exclude-standard').splitlines(),'driver_sha256':hashlib.sha256((w/'gdconfig/scripts/tsv_merge_pro.py').read_bytes()).hexdigest()}
    contexts[label]=ctx
(ROOT/'context-before.json').write_text(json.dumps({'at':datetime.now().isoformat(),'contexts':contexts},ensure_ascii=False,indent=2),encoding='utf-8')
for label,c in contexts.items():print(json.dumps({'label':label,'ours':c['ours'],'target':c['target'],'base':c['base'],'mr':c['mr']},ensure_ascii=False))
