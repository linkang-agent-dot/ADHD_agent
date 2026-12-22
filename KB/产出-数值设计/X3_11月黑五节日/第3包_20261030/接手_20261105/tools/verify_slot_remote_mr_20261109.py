"""Verify exact requested source ref and GitLab's mergeability; never merge the MR."""
from pathlib import Path
import subprocess,os,json,time,urllib.request,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');branch='feature/bf-slot-v1-df-20261105';expected='cb811c2ed504731a20aeaf2cafba4d1725c9805c';env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
local=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],env=env).decode().strip();remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/'+branch],env=env).decode().split();assert len(remote)==2 and remote[0]==local==expected
token=os.environ['GITLAB_TAP4FUN_TOKEN'];url='https://git.tap4fun.com/api/v4/projects/2859/merge_requests/5230?with_merge_status_recheck=true';history=[]
prior=O/'远端源分支与MR核验.json'
if prior.exists():history=json.loads(prior.read_text(encoding='utf-8'))['MR_readbacks']
for attempt in range(9):
 req=urllib.request.Request(url,headers={'PRIVATE-TOKEN':token})
 with urllib.request.urlopen(req,timeout=40) as response:m=json.load(response)
 data={k:m.get(k) for k in ['iid','web_url','state','title','source_branch','target_branch','sha','merge_status','detailed_merge_status','has_conflicts','work_in_progress','draft','diff_refs']};data['at']=datetime.datetime.now().astimezone().isoformat();history.append(data)
 (O/'远端源分支与MR核验.json').write_text(json.dumps({'local_SHA':local,'remote_source_SHA':remote[0],'remote_source_ref':remote[1],'source_exact_verified':True,'target_not_merged':True,'MR_readbacks':history},ensure_ascii=False,indent=2),encoding='utf-8')
 assert m['source_branch']==branch and m['target_branch']=='dev_festival' and m['state']=='opened' and m['sha']==expected
 if m.get('merge_status')=='can_be_merged' and not m.get('has_conflicts'):break
 print('MR merge status:',m.get('merge_status'),m.get('detailed_merge_status'),flush=True);time.sleep(5)
else:raise RuntimeError('MR did not become can_be_merged; inspect readbacks')
print(json.dumps({'commit':local,'remote_SHA_matches':True,'merge_status':m.get('merge_status'),'detailed_merge_status':m.get('detailed_merge_status'),'has_conflicts':m.get('has_conflicts'),'WIP':m.get('work_in_progress'),'draft':m.get('draft'),'target_merged':False,'url':m['web_url']},ensure_ascii=False),flush=True)
