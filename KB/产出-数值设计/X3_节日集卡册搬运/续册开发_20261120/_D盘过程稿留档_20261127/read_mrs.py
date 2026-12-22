from pathlib import Path
import json,os,sys,winreg
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as key: os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(key,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
out={}
for iid in [5948,5957]:
    mr=gitlab_mr._req('GET',gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid)+'?with_merge_status_recheck=true')
    out[str(iid)]={k:mr.get(k) for k in ['iid','sha','draft','state','has_conflicts','merge_status','detailed_merge_status','web_url','target_branch']}
Path(__file__).with_name('mr-readback.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out))
