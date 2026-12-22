import os,json,subprocess,time,urllib.request,urllib.parse,concurrent.futures,winreg
from pathlib import Path
from datetime import datetime
OUT=Path(__file__).parent
ENV={**os.environ,'GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0'}
def git(path,*args,timeout=90):
    p=subprocess.run(['git','-c','core.quotePath=false','-C',path,*args],capture_output=True,env=ENV,timeout=timeout)
    return p.returncode,p.stdout.decode('utf-8','replace'),p.stderr.decode('utf-8','replace')
def worktrees(repo):
    rc,so,se=git(repo,'worktree','list','--porcelain')
    if rc:return [],se
    return [dict(line.split(' ',1) if ' ' in line else (line,'') for line in block.splitlines()) for block in so.strip().split('\n\n')],None
def token():
    v=os.environ.get('GITLAB_TAP4FUN_TOKEN')
    if v:return v
    for root,key in [(winreg.HKEY_CURRENT_USER,'Environment'),(winreg.HKEY_LOCAL_MACHINE,r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment')]:
        try:
            with winreg.OpenKey(root,key) as k:return winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
        except OSError:pass
    return None
TOKEN=token()
def mr(branch):
    if not TOKEN:return {'error':'token unavailable'}
    url='https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/merge_requests?'+urllib.parse.urlencode({'source_branch':branch,'scope':'all','per_page':100})
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'PRIVATE-TOKEN':TOKEN}),timeout=30) as r:x=json.load(r)
        return [{k:m.get(k) for k in ['iid','state','target_branch','sha','merged_at','updated_at','web_url','author']} for m in x]
    except Exception as e:return {'error':str(e)}
rc,so,se=git('C:/x3-project','ls-remote','--heads','origin',timeout=90)
remote=dict((line.split()[1],line.split()[0]) for line in so.splitlines()) if rc==0 else {}
allwt,err=worktrees('C:/x3-project')
def audit(w):
    p=w['worktree'];branch=w.get('branch','');out={**w,'branch_name':branch.removeprefix('refs/heads/')}
    rc,gd,se=git(p,'rev-parse','--absolute-git-dir');gd=Path(gd.strip()) if rc==0 else None
    out['gitdir']=str(gd);out['midstate']=[f for f in ['MERGE_HEAD','CHERRY_PICK_HEAD','REBASE_HEAD','REVERT_HEAD','rebase-merge','rebase-apply'] if gd and (gd/f).exists()]
    out['head_reflog_mtime']=max([(gd/f).stat().st_mtime for f in ['HEAD','logs/HEAD'] if gd and (gd/f).exists()],default=0)
    rc,so,se=git(p,'status','--porcelain=v1','-z','-uall');out['status_rc']=rc;out['status_error']=se
    lines=so.split('\0');out['status_total']=len([l for l in lines if l]);out['status_real']=[l for l in lines if l and not l[3:].startswith(('.githooks/','git-hooks/'))]
    out['pushed_exact']=remote.get(branch)==w.get('HEAD');out['remote_branch_sha']=remote.get(branch)
    out['contained_remote_base']=[]
    for b in ['dev','dev_festival','master','qa']:
        sha=remote.get('refs/heads/'+b)
        if not sha:continue
        rc,so,se=git(p,'merge-base','--is-ancestor',w['HEAD'],sha)
        if rc==0:out['contained_remote_base'].append(b)
        elif rc>1:out.setdefault('ancestor_errors',[]).append([b,se])
    rc,so,se=git(p,'log','--format=%H','HEAD','--not','--remotes=origin');out['only_local_count']=len(so.splitlines()) if rc==0 else None
    out['mrs']=mr(out['branch_name'])
    print(p,'dirty',len(out['status_real']),'pushed',out['pushed_exact'],'base',out['contained_remote_base'],flush=True)
    return out
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for r in ex.map(audit,[w for w in allwt if w['worktree'].lower().startswith('c:') and w['worktree'].lower()!='c:/x3-project']):
        results.append(r)
        (OUT/'inventory_worktrees_20261112.json').write_text(json.dumps({'time':datetime.now().astimezone().isoformat(),'remote_rc':rc,'remote_error':se,'all_worktrees':allwt,'audits':results},ensure_ascii=False),encoding='utf-8')
old=Path('C:/x3/gdconfig');oldwt,olderr=worktrees(str(old)) if old.exists() else ([], 'absent')
(OUT/'inventory_old_worktrees_20261112.json').write_text(json.dumps({'old_worktrees':oldwt,'error':olderr},ensure_ascii=False),encoding='utf-8')
print('DONE old worktrees',len(oldwt),flush=True)
