"""Use standard GitLab MR API helper, idempotent by source branch."""
from pathlib import Path
import sys,json,urllib.parse,subprocess
from mr_preflight import api_module
P=Path(__file__).parent
m=api_module();base=m.API+'/projects/2859'
project=m._req('GET',base);assert project['path_with_namespace']=='x3/x3-project'
if sys.argv[1]=='preflight':
 (P/'api_preflight.json').write_text(json.dumps({'authenticated':True,'project_id':project['id'],'path':project['path_with_namespace']},ensure_ascii=False,indent=2),encoding='utf-8')
 print('GitLab authenticated: x3/x3-project 2859');sys.exit()
receipts=[]
for label,target in [('df','dev_festival'),('dev','dev')]:
 wt=fr'D:\X3Worktrees\visit105609-{label}-20261119'
 branch=subprocess.check_output(['git','-C',wt,'branch','--show-current']).decode().strip()
 head=subprocess.check_output(['git','-C',wt,'rev-parse','HEAD']).decode().strip()
 remote=m._req('GET',base+'/repository/branches/'+urllib.parse.quote(branch,safe=''))
 assert remote['commit']['id']==head
 q=urllib.parse.urlencode({'source_branch':branch,'state':'all','per_page':100})
 def find():
  rows=m._req('GET',base+'/merge_requests?'+q);assert isinstance(rows,list)
  return [x for x in rows if x['source_branch']==branch and x['target_branch']==target]
 found=find();assert len(found)<=1
 if found:mr=found[0]
 else:
  try:
   mr=m._req('POST',base+'/merge_requests',{'source_branch':branch,'target_branch':target,'title':'X3NEW-黑五之约105609拜访奖励改为星璃老虎机币8/1','description':(P/f'{label}_mr_description.md').read_text(encoding='utf-8')})
  except BaseException:
   found=find()
   if len(found)!=1:raise
   mr=found[0]
 mr=m._req('GET',base+'/merge_requests/'+str(mr['iid']))
 assert mr['sha']==head and mr['state']=='opened'
 diffs=m._req('GET',base+'/merge_requests/'+str(mr['iid'])+'/diffs?per_page=100')
 (P/f'{label}_mr_receipt.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
 (P/f'{label}_mr_diffs.json').write_text(json.dumps(diffs,ensure_ascii=False,indent=2),encoding='utf-8')
 print('MR_DIFF',label,mr['iid'],[d.get('new_path') for d in diffs])
 if not diffs:
  print('DIFF_PENDING: MR已建立并落回执；GitLab异步计算中，下一次独立调用按source恢复核验，禁止重复建单。')
  sys.exit(3)
 assert {d['new_path'] for d in diffs}=={'gdconfig/tsv/Reward__Reward.tsv','gdconfig/tsv/ActvVisitPack__ActvVisitPack.tsv','gdconfig/tsv/ActvVisitPack__ActvVisitPackReward.tsv'}
 receipts.append(mr)
 print(json.dumps({k:mr.get(k) for k in ['iid','web_url','sha','state','source_branch','target_branch','has_conflicts','detailed_merge_status']},ensure_ascii=False))
# Add counterpart links using the standard UTF-8 helper; do not merge either MR.
for mr,other,label in [(receipts[0],receipts[1],'df'),(receipts[1],receipts[0],'dev')]:
 desc=(P/f'{label}_mr_description.md').read_text(encoding='utf-8')+f'\n\n对应另一分支MR：{other["web_url"]}（!{other["iid"]}）。'
 updated=m._req('PUT',base+'/merge_requests/'+str(mr['iid']),{'description':desc})
 assert updated['description']==desc
