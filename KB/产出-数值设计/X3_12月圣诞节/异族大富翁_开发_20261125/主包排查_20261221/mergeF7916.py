from fbase import *
import time
p='/merge_requests/7916'
head='e3cf0093c001b78a3498bef35a22d2684428c45c'
m=api(p)
print(m['state'],m['target_branch'],m['sha'],m['detailed_merge_status'],(m.get('head_pipeline') or {}).get('status'))
assert m['sha']==head and m['target_branch']=='master' and m['source_branch']==branch
if m['state']=='opened':
 assert set(x['new_path'] for x in api(p+'/diffs'))==set(ps)
 assert not m['has_conflicts'] and m['head_pipeline']['status']=='success' and m['detailed_merge_status']=='mergeable'
 r=s.put(base+p+'/merge',data={'sha':head},timeout=45)
 print('PUT',r.status_code)
 for _ in range(5):
  m=api(p)
  if m['state']=='merged':break
  time.sleep(2)
print(m['state'],m['merge_commit_sha'])
assert m['state']=='merged'
h=m['merge_commit_sha'] or m['squash_commit_sha'] or head
tipnow=api('/repository/branches/master')['commit']['id']
assert tipnow==h or any(b['name']=='master' for b in api('/repository/commits/'+h+'/refs?type=branch&per_page=100'))
print('master verified',tipnow)
