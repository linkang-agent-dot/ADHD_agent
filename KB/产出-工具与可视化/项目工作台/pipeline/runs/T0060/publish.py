from work import *
fetch()
x=remote()
h=wg('rev-parse','HEAD').decode().strip()
assert h.startswith('3e3a3aed680')
assert not wg('log','--oneline','1aefb40b..origin/dev_festival','--',*paths,p)
a,b=raw('master'),wg('show','HEAD:'+p)
print('guard',len(guard(a,b)),len(guard(b,a)),flush=True)
assert not guard(a,b) and len(guard(b,a))==112
assert not wg('diff','6374ca81','HEAD','--',*paths)
if x['sha']!=h:
 assert x['sha'].startswith('1aefb40b')
 wg('push','origin','HEAD:refs/heads/'+branch)
v=wg('ls-remote','origin','refs/heads/'+branch).decode().split()[0]
print('REMOTE',v,flush=True)
assert v==h
import time
for i in range(8):
 x=remote()
 if x['sha']==h:break
 time.sleep(2)
assert x['sha']==h and x['draft']
print('pipeline',(x.get('head_pipeline') or {}).get('web_url'))
print('diffs',[f['new_path'] for f in get('merge_requests/7966/diffs')])
