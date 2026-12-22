import requests,winreg,subprocess as sp,os,sys
from pathlib import Path
token=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
url='https://git.tap4fun.com/x3/x3-project.git'
def get(endpoint,**kw):
 a=requests.get('https://git.tap4fun.com/api/v4/projects/2859/'+endpoint,params=kw,headers={'PRIVATE-TOKEN':token},timeout=25)
 a.raise_for_status()
 return a.json()
p='client/Assets/Editor/Config/tableResInfo.txt'
dk='DK_FurnitureSuitPreview40'
def git(*args,wd='.',check=True):
 env=dict(os.environ,GIT_CONFIG_COUNT='2',GIT_CONFIG_KEY_0='http.sslBackend',GIT_CONFIG_VALUE_0='openssl',GIT_CONFIG_KEY_1='http.https://git.tap4fun.com/.extraHeader',GIT_CONFIG_VALUE_1='Authorization: Basic '+__import__('base64').b64encode(('oauth2:'+token).encode()).decode(),GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0')
 return sp.run(['git',*args],cwd=wd,env=env,stdout=sp.PIPE,check=check).stdout
import base64,datetime as dt
from urllib.parse import quote
def raw(ref):return base64.b64decode(get('repository/files/'+quote(p,safe=''),ref=ref)['content'])
def guard(a,b):return sorted(x.decode() for x in set(a.split())-set(b.split()) if x.startswith(b'DK_'))
def dedupe():
 for state in ['opened','merged']:
  opts={} if state=='opened' else dict(updated_after=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=1)).isoformat())
  for page in range(1,20):
   a=get('merge_requests',state=state,target_branch='dev_festival',per_page=100,page=page,**opts)
   print(state,len(a),flush=True)
   def check(x):
    files=get('merge_requests/'+str(x['iid'])+'/diffs',per_page=100)
    if any(y['new_path']==p for y in files) or any(k in x['title'] for k in ('白名单','Preview40','tableResInfo','极光圣夜馆')):print(x['iid'],x['title'],x['source_branch'],flush=True)
   from concurrent.futures import ThreadPoolExecutor
   with ThreadPoolExecutor(5) as pool:list(pool.map(check,a))
   if len(a)<100:break
repo=Path('C:/x3-wt/C060.git')
wt=Path('C:/x3-wt/C060-fix')
branch='fix/dev_festival-preview40-20261222'
def bg(*args):return git(*args,wd=repo)
def wg(*args):return git(*args,wd=wt)
def fetch():
 bg('fetch','--no-tags','origin','refs/heads/dev_festival:refs/remotes/origin/dev_festival','refs/heads/master:refs/remotes/origin/master')
x=get('merge_requests/7966')
print(x['sha'],x['target_branch'],x['state'],x['draft'],x['description'][:180],(x.get('head_pipeline') or {}).get('web_url'))
print([(d['new_path'],d['diff'][:230]) for d in get('merge_requests/7966/diffs')])
