"""Use the established UTF-8 GitLab helper; create/recover one asset-only MR."""
from pathlib import Path
from mr_preflight import api_module
import json,urllib.parse,subprocess
P=Path(__file__).parent
BRANCH='fix/adina-supreme-plate-v22-dev-20261119'
HEAD='929ceb11b840a2d2672c31c81709e956f1a94b83'
REL='client/Assets/Res/UI/Spirits/Skin/img_heros_card_skin_title_supreme_adina.png'
m=api_module();base=m.API+'/projects/2859'
remote=m._req('GET',base+'/repository/branches/'+urllib.parse.quote(BRANCH,safe=''))
assert remote['commit']['id']==HEAD
q=urllib.parse.urlencode({'source_branch':BRANCH,'state':'all','per_page':100})
def find():
 rows=m._req('GET',base+'/merge_requests?'+q)
 assert isinstance(rows,list)
 return [x for x in rows if x['source_branch']==BRANCH and x['target_branch']=='dev']
found=find();assert len(found)<=1
if found:
 mr=found[0]
else:
 desc=(P/'dev_mr_description.md').read_text(encoding='utf-8')
 try:
  mr=m._req('POST',base+'/merge_requests',{'source_branch':BRANCH,'target_branch':'dev',
       'title':'X3NEW-阿迪娜至尊标签底板包字与对比度修正','description':desc})
 except BaseException:
  found=find()
  if len(found)!=1:raise
  mr=found[0]
assert mr['state']=='opened' and not mr.get('work_in_progress',False)
mr=m._req('GET',base+'/merge_requests/'+str(mr['iid']))
assert mr['sha']==HEAD and mr['target_branch']=='dev'
diffs=m._req('GET',base+'/merge_requests/'+str(mr['iid'])+'/diffs?per_page=100')
assert isinstance(diffs,list) and len(diffs)==1
assert diffs[0]['old_path']==REL and diffs[0]['new_path']==REL
assert not diffs[0].get('new_file') and not diffs[0].get('deleted_file')
(P/'dev_mr_receipt.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'dev_mr_diffs.json').write_text(json.dumps(diffs,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:mr.get(k) for k in ['iid','web_url','sha','state','source_branch','target_branch','has_conflicts','detailed_merge_status']},ensure_ascii=False))
