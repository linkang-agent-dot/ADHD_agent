"""Publish only the authorized frozen branch and its WIP MR, never merge it."""
from pathlib import Path
import argparse,json,subprocess,os,winreg,urllib.request,urllib.parse,hashlib,datetime
R=Path(__file__).resolve().parents[1];O=R/'完整基座MR_2039更正';rec=json.loads((O/'本地完整基座提交.json').read_text(encoding='utf-8'));W=Path(rec['wt']);branch=rec['branch'];sha=rec['commit'];env=os.environ.copy()
if not env.get('GITLAB_TAP4FUN_TOKEN'):
 with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key:env['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(key,'GITLAB_TAP4FUN_TOKEN')[0]
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode().strip()
def api(path):
 req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers={'PRIVATE-TOKEN':env['GITLAB_TAP4FUN_TOKEN']})
 with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
assert git('branch','--show-current')==branch and git('rev-parse','HEAD')==sha
ap=argparse.ArgumentParser();ap.add_argument('action',choices=['push','mr','readback']);a=ap.parse_args()
assert api('')['path_with_namespace']=='x3/x3-project'
if a.action=='push':
 with (O/'push.log').open('wb') as f:p=subprocess.run(['git','-C',str(W),'push','-u','origin',branch],env=env,stdout=f,stderr=subprocess.STDOUT)
 remote=git('ls-remote','origin','refs/heads/'+branch);assert remote==sha+'\trefs/heads/'+branch,('remote SHA mismatch; see push.log',p.returncode,remote)
 assert not git('log','origin/'+branch+'..'+branch,'--oneline')
 receipt={'branch':branch,'local_sha':sha,'remote_readback':remote,'no_unpushed_commits':True,'push_process_exit':p.returncode,'log':str(O/'push.log'),'log_sha256':hashlib.sha256((O/'push.log').read_bytes()).hexdigest(),'verified_at':datetime.datetime.now().astimezone().isoformat(),'merged':False,'deployed':False}
 (O/'推送逐SHA核对.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('PUSH_VERIFIED',branch,sha)
else:
 assert git('ls-remote','origin','refs/heads/'+branch)==sha+'\trefs/heads/'+branch
 query='merge_requests?source_branch='+urllib.parse.quote(branch,safe='')+'&state=all';matches=[m for m in api(query) if m['target_branch']=='dev_festival']
 if a.action=='mr' and not matches:
  desc=O/'MR说明.md';assert desc.exists()
  cmd=['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py','create','--project','x3','--source',branch,'--target','dev_festival','--title','WIP: X3NEW-3791 星璃老虎机完整R6基座（代码配置协议DK，待507/508集成）','--desc-file',str(desc)]
  with (O/'mr_create.log').open('wb') as f:p=subprocess.run(cmd,env=env,stdout=f,stderr=subprocess.STDOUT)
  matches=[m for m in api(query) if m['target_branch']=='dev_festival']
 assert len(matches)==1,('Expected exactly one base MR',[(m['iid'],m['state']) for m in matches])
 m=api('merge_requests/'+str(matches[0]['iid']));assert m['sha']==sha and m['source_branch']==branch and m['target_branch']=='dev_festival' and m['state']=='opened' and (m.get('work_in_progress') or m.get('draft'))
 expected=(O/'MR说明.md').read_text(encoding='utf-8');actual=m['description'];assert actual.rstrip('\r\n')==expected.rstrip('\r\n')
 (O/'MR描述回读核对.json').write_text(json.dumps({'raw_equal':actual==expected,'equal_ignoring_only_terminal_newline':True,'local_length':len(expected),'remote_length':len(actual),'local_sha256':hashlib.sha256(expected.encode()).hexdigest(),'remote_sha256':hashlib.sha256(actual.encode()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
 (O/'MR实际回读.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print('WIP_MR_READBACK',m['iid'],m['web_url'],sha,m.get('detailed_merge_status'),m.get('has_conflicts'))
