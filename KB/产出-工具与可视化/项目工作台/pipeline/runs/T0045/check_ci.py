import winreg,requests,re,os
t=os.getenv('GITLAB_TAP4FUN_TOKEN') or winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
def get(path,raw=False):
 a=requests.get('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers={'PRIVATE-TOKEN':t},timeout=18)
 a.raise_for_status()
 return a.content.decode('utf8','replace') if raw else a.json()
def lines(i):
 return [x for x in re.sub(r'\x1b\[[0-9;]*[A-Za-z]','',get('jobs/'+str(i)+'/trace',True)).splitlines() if not re.search('token|secret|password|credential|https?://|authorization|api.key|private.key',x,re.I)]
import concurrent.futures,urllib.parse,datetime
sha='43ba4643'
c=get('repository/commits/'+sha)
print(c['author_name'],c['parent_ids'])
def file(f,b=sha):
 return get('repository/files/'+urllib.parse.quote(f,safe='')+'/raw?ref='+b,True)
import ast,pathlib
f='scripts/ci/publish_android_dlc.py'
s=file(f)
node=next(x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef) and x.name=='preflight_svn_working_copy')
from pathlib import Path
exec(ast.get_source_segment(s,node))
d=get('jobs/193881/artifacts/dlc-publish-m4-build-manifest.json')
target=Path('/Volumes/Data/x3/svn/patch_svn/dlc/android')
assert not target.exists()
ok,msg=preflight_svn_working_copy(target)
assert not ok and msg.replace(chr(92),'/')==d['error_summary']
print('matched',d['failed_stage'],d['stage_timings_sec'])
def inspect_mr(x):
 diff=get('merge_requests/'+str(x['iid'])+'/diffs?per_page=100')
 if any(y['new_path'] in [f,'.gitlab-ci.yml'] for y in diff):print(x['iid'],x['title'][:80])
with concurrent.futures.ThreadPoolExecutor(6) as ex:
 for query in ['state=opened','state=merged&updated_after='+ (datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')]:
  ms=get('merge_requests?per_page=100&'+query)
  print(query,len(ms));list(ex.map(inspect_mr,ms))
print('done')