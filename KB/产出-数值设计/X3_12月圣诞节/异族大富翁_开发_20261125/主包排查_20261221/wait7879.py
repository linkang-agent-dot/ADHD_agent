from ml import *
import time
for i in range(35):
 m=api('/merge_requests/7879')
 print(m['state'],m['detailed_merge_status'],(m.get('head_pipeline') or {}).get('status'),flush=True)
 if m['state']=='merged':
  h=m.get('merge_commit_sha') or m.get('squash_commit_sha') or m['sha']
  print(h,api('/repository/branches/master')['commit']['id'],any(b['name']=='master' for b in api('/repository/commits/'+h+'/refs?type=branch&per_page=100')))
  break
 if not m.get('merge_when_pipeline_succeeds') or m['head_pipeline']['status']=='failed':break
 time.sleep(12)
