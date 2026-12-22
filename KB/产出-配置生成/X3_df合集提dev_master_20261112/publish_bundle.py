import argparse,json,os,subprocess,urllib.parse,urllib.request,winreg
from pathlib import Path
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);ap.add_argument('action',choices=['push','mr','verify']);a=ap.parse_args();t=a.target
branch=f'feature/bf-df-sync-{t}-20261112';wt=fr'D:\x3p-wt-bf-df-sync-{t}-20261112'
token=os.environ.get('GITLAB_TAP4FUN_TOKEN')
if not token:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=90) as r:return json.load(r)
def git(*args):return subprocess.check_output(['git','-C',wt,*args]).decode().strip()
def load(n):return json.loads((here/n).read_text(encoding='utf-8'))
assert api('')['path_with_namespace']=='x3/x3-project'
tip=git('rev-parse','HEAD');v=load(f'{t}_final_verification.json');c=load(f'{t}_final_compile.json')
assert tip==v['tip']==c['tip'] and c['errors']==0 and c['process_exit']==0
assert len(v['gates'])==2 and all(g['exit']==0 for g in v['gates'])
assert git('branch','--show-current')==branch and not git('status','--porcelain')
query='merge_requests?state=opened&source_branch='+urllib.parse.quote(branch,safe='')
mrs=api(query)
if t=='master':assert len(mrs)==1 and mrs[0]['iid']==5483
if a.action=='push':
    env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
    with (here/f'{t}_final_push.log').open('wb') as f:proc=subprocess.run(['git','-C',wt,'push','-u','origin',branch],stdout=f,stderr=subprocess.STDOUT,env=env)
    assert proc.returncode==0,'push failed; inspect log'
remote=git('ls-remote','origin','refs/heads/'+branch).split()[0]
assert remote==tip,(tip,remote)
(here/f'{t}_remote_verify.json').write_text(json.dumps({'branch':branch,'local_tip':tip,'remote_tip':remote,'command':['git','-C',wt,'ls-remote','origin','refs/heads/'+branch]},ensure_ascii=False,indent=2),encoding='utf-8')
if a.action=='mr':
    desc=(here/f'{t}_mr_description.md').read_text(encoding='utf-8')
    payload={'title':f'X3NEW-黑五df已合功能同步{t}全量合集（含每日任务名与QTE修复）','description':desc}
    if mrs:
        assert len(mrs)==1 and mrs[0]['target_branch']==t
        m=api(f"merge_requests/{mrs[0]['iid']}",'PUT',payload)
    else:
        m=api('merge_requests','POST',{**payload,'source_branch':branch,'target_branch':t,'remove_source_branch':False})
    assert m['description'].rstrip('\n')==desc.rstrip('\n'),'GitLab may strip the terminal newline; all remaining content must match'
    m=api(f"merge_requests/{m['iid']}?with_merge_status_recheck=true")
elif mrs:m=api(f"merge_requests/{mrs[0]['iid']}?with_merge_status_recheck=true")
else:m=None
if m:
    assert m['sha']==tip and m['state']=='opened' and not m.get('draft',m.get('work_in_progress',False)),m
    (here/f"MR{m['iid']}_remote.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:m.get(k) for k in ['iid','web_url','sha','state','draft','merge_status','detailed_merge_status','has_conflicts','source_branch','target_branch']},ensure_ascii=False),flush=True)
else:print(json.dumps({'branch':branch,'remote_tip':remote,'mr':'not created yet'}),flush=True)
