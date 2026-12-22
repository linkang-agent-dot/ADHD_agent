from pathlib import Path
from datetime import datetime
import json,os,sys,winreg
root=Path(__file__).parent;path=root/'ai-retrigger-receipt.json';assert not path.exists(),'Do not retrigger repeatedly'
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
ready=json.loads((root/'ready-receipt.json').read_text(encoding='utf-8'))['mrs'];out={'at':datetime.now().astimezone().isoformat(),'method':'Authorized AI rereview via documented close/reopen MR event; no branch changes or merge','mrs':{}}
for iid in [5948,5957]:
    url=gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid);before=gitlab_mr._req('GET',url)
    assert not before['draft'] and before['state']=='opened' and before['sha']==ready[str(iid)]['sha']
    notes=gitlab_mr._req('GET',url+'/notes?per_page=100&sort=desc&order_by=created_at')
    item={'sha':before['sha'],'started_at':datetime.now().astimezone().isoformat(),'existing_note_ids':[n['id'] for n in notes],'events':[]};out['mrs'][str(iid)]=item
    path.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    gitlab_mr._req('PUT',url,{'state_event':'close'});closed=gitlab_mr._req('GET',url);assert closed['state']=='closed'
    item['events'].append('closed');path.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    gitlab_mr._req('PUT',url,{'state_event':'reopen'});after=gitlab_mr._req('GET',url)
    assert after['state']=='opened' and not after['draft'] and after['sha']==before['sha']
    item['events'].append('reopened');item['verified_at']=datetime.now().astimezone().isoformat();path.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(iid,'reopened Ready; current-SHA AI rereview triggered, result pending',flush=True)
