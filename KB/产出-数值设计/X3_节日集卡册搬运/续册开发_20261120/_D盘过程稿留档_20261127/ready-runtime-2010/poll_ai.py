from pathlib import Path
from datetime import datetime
import json,os,sys,winreg
root=Path(__file__).parent
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
run=json.loads((root/'ai-retrigger-receipt.json').read_text(encoding='utf-8'));out={'at':datetime.now().astimezone().isoformat(),'mrs':{}}
for iid in [5948,5957]:
    url=gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid)
    mr=gitlab_mr._req('GET',url);assert mr['state']=='opened' and not mr['draft'] and mr['sha']==run['mrs'][str(iid)]['sha']
    notes=gitlab_mr._req('GET',url+'/notes?per_page=100&sort=desc&order_by=updated_at')
    ai=[n for n in notes if n.get('author',{}).get('username')=='pf-robot' and not n.get('system') and ('审查' in n['body'] or 'AI' in n['body'])]
    fresh=[n for n in ai if n['updated_at']>=run['mrs'][str(iid)]['started_at']]
    out['mrs'][str(iid)]={'sha':mr['sha'],'has_conflicts':mr.get('has_conflicts'),'latest_ai':[{k:n.get(k) for k in ['id','created_at','updated_at','body']} for n in ai[:3]],'fresh_review_ids':[n['id'] for n in fresh]}
    print(iid,'fresh',[(n['id'],n['updated_at'],n['body'][:240]) for n in fresh],flush=True)
(root/'ai-current-state.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
