import json,subprocess,urllib.request,winreg
from pathlib import Path
here=Path(__file__).resolve().parent/'restore8501';p=json.loads((here/'master_commit_receipt.json').read_text(encoding='utf-8'));tip=p['tip']
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data else None)
    with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
m=api('merge_requests/5483');assert m['state']=='opened' and m['sha']==tip and not m.get('draft')
body=(here/'master_mr_description.md').read_text(encoding='utf-8');assert m['description'].rstrip('\n')==body.rstrip('\n')
remote=subprocess.check_output(['git','-C',p['wt'],'ls-remote','origin','refs/heads/'+p['branch']]).decode().split()[0];assert remote==tip
closed=api('merge_requests/5483','PUT',{'state_event':'close'});assert closed['state']=='closed'
(here/'master_mr_reopen_inflight.json').write_text(json.dumps({'iid':5483,'tip':tip,'closed':True}),encoding='utf-8')
opened=api('merge_requests/5483','PUT',{'state_event':'reopen'});assert opened['state']=='opened'
m=api('merge_requests/5483?with_merge_status_recheck=true');assert m['state']=='opened' and m['sha']==tip and not m.get('draft')
summary={k:m.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']};summary.update(target='master',source_branch=p['branch'],remote_sha=remote,closed_then_reopened=True,new_ai_result='pending',push_exit=0,push_log=str(here/'master_push.log'),body_readback_matches=True)
(here/'master_mr_remote.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(here/'master_publish_receipt.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False))
subprocess.run(['python',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',f'master !5483已推并close→reopen，新tip{tip}，ls-remote/API SHA一致，opened非Draft。8501三行原字节补回，Export0+单表双向审计；VC2671保留。原API SHA延迟刷新已恢复，未重复push；新AI待回。df小MR!5492 tip0e2f9f6c071，dev!5490 tipbeec48f58fb，均已重开。'],check=True)
