import winreg,requests,sys,os
t=os.getenv('GITLAB_TAP4FUN_TOKEN') or winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
s=requests.Session()
s.headers['PRIVATE-TOKEN']=t
def get(endpoint,**kw):
 try:
  a=s.get('https://git.tap4fun.com/api/v4/projects/2859/'+endpoint,params=kw,timeout=14)
  if a.status_code!=200:raise SystemExit((endpoint,a.status_code))
  return a.json() if 'json' in a.headers.get('Content-Type','') else a.text
 except requests.RequestException as e:raise SystemExit(type(e).__name__)
T='client/Assets/Editor/Config/tableResInfo.txt'
def table(ref):return get('repository/files/'+T.replace('/','%2F')+'/raw',ref=ref).splitlines()
import subprocess as sp,base64,pathlib
base='C:/x3-wt/C065-base'
wt='C:/x3-wt/C065-trail'
branch='fix/dev-ondemand-trail-20261222'
env=dict(os.environ,GIT_CONFIG_COUNT='3',GIT_CONFIG_KEY_2='http.sslBackend',GIT_CONFIG_VALUE_2='openssl',GIT_CONFIG_KEY_0='http.https://git.tap4fun.com/.extraHeader',GIT_CONFIG_VALUE_0='Authorization: Basic '+base64.b64encode(('oauth2:'+t).encode()).decode(),GIT_CONFIG_KEY_1='credential.helper',GIT_CONFIG_VALUE_1='',GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1')
def git(*args,cwd=base,data=None):
 a=sp.run(['git','-C',cwd,*args],env=env,input=data,capture_output=True)
 if a.returncode:
  import re
  print(re.sub('https?://[^ ]+|Authorization:.*','***',a.stderr.decode(errors='replace').replace(t,'***').replace(env['GIT_CONFIG_VALUE_0'],'***'))[:450]);sys.exit(a.returncode)
 return a.stdout
def fetch():
 git('fetch','--no-tags','origin','dev:refs/remotes/origin/dev','master:refs/remotes/origin/master','dev_festival:refs/remotes/origin/dev_festival')
 print(git('rev-parse','origin/dev').decode())
fetch()
assert git('rev-parse','origin/dev')==git('rev-parse','3dfa92f8226~')
desc='C065 失败 job https://git.tap4fun.com/x3/x3-project/-/jobs/196287 （dev 4bec00e8）。c6robot 的单父导表提交 01fc5d6fb07（liyinghe 装潢图鉴 122992）相对 f56a5e0cfc2 删除 23 行，导致圣夜号拖尾未被收集到 OnDemand。仅反向恢复 tableResInfo.txt 这 23 项，失败版 0/23，修复版 23/23，DK 注册及实体检查 0 项未就绪。合入后请在含修复的 dev 新流水线重跑 publish_android_dlc_m4，不重试旧 SHA。'
print(git('push','-o','merge_request.create','-o','merge_request.target=dev','-o','merge_request.description='+desc,'origin',branch+':refs/heads/'+branch).decode())
assert git('ls-remote','origin','refs/heads/'+branch).split()[0]==git('rev-parse',branch).strip()
print('[PUSH-VERIFY] 3dfa92f8226')
for a in get('merge_requests',source_branch=branch):print(a['web_url'],a['state'],a['target_branch'],a['sha'],a['description']==desc)
