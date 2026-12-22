from ml import *
p='/merge_requests/7879'
m=api(p)
assert m['sha']=='a01acc08a6ad6a7a4695dd4295d0442652e8a83c' and m['target_branch']=='master' and m['source_branch']==branch
if m['state']=='opened' and not m.get('merge_when_pipeline_succeeds'):
 assert not m['has_conflicts']
 data={'sha':m['sha']}
 if (m.get('head_pipeline') or {}).get('status') in ['running','pending','created','preparing']:data['merge_when_pipeline_succeeds']='true'
 r=s.put(base+p+'/merge',data=data,timeout=35)
 print('PUT',r.status_code)
m=api(p)
print(m['state'],m['detailed_merge_status'],m.get('merge_when_pipeline_succeeds'),m.get('merge_commit_sha'),(m.get('head_pipeline') or {}).get('status'))
if m['state']=='merged':
 h=m.get('merge_commit_sha') or m.get('squash_commit_sha') or m['sha']
 print('master',any(b['name']=='master' for b in api('/repository/commits/'+h+'/refs?type=branch&per_page=100')))
else:
 print([(j['name'],j['status']) for j in api('/pipelines/'+str(m['head_pipeline']['id'])+'/jobs?per_page=100') if j['status'] not in ['skipped','success','manual']][:15])
