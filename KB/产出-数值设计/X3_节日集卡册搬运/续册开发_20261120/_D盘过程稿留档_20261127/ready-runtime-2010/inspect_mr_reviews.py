from pathlib import Path
import json,os,sys,winreg
root=Path(__file__).parent
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
result={}
for iid in [5948,5957]:
    url=gitlab_mr.API+'/projects/2859/merge_requests/'+str(iid)
    mr=gitlab_mr._req('GET',url)
    notes=gitlab_mr._req('GET',url+'/notes?per_page=100&sort=desc&order_by=created_at')
    (root/('mr-'+str(iid)+'-snapshot.json')).write_text(json.dumps({'mr':mr,'notes':notes},ensure_ascii=False,indent=2),encoding='utf-8')
    result[str(iid)]={'title':mr['title'],'sha':mr['sha'],'reviewers':mr.get('reviewers'),'draft':mr['draft'],'ai_notes':[{'id':n['id'],'author':n['author']['username'],'at':n['created_at'],'body':n['body']} for n in notes if 'AI 代码审查报告' in n['body']][:2]}
(root/'mr-review-snapshot.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for iid,item in result.items():print(iid,item['title'],item['sha'],'AI notes',[(n['id'],n['at'],n['body'][:160]) for n in item['ai_notes']])
