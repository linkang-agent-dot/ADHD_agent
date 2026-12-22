import os,subprocess as sp,winreg,base64,sys
from pathlib import Path
G=Path(__file__).resolve().parent/'DF.git'
def git(*args,limit=240,inp=None):
 env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1',GIT_CONFIG_COUNT='2',GIT_CONFIG_KEY_0='http.https://git.tap4fun.com/.extraHeader',GIT_CONFIG_VALUE_0='Authorization: Basic '+base64.b64encode(('oauth2:'+winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]).encode()).decode(),GIT_CONFIG_KEY_1='credential.helper',GIT_CONFIG_VALUE_1='')
 r=sp.run(['git','--git-dir',str(G),*args],env=env,capture_output=True,timeout=limit,input=inp)
 if r.returncode:raise RuntimeError(r.returncode,[x for x in ['authentication','filter','denied','timeout','not found','permission','unable','unknown','not our ref','fatal','invalid'] if x in r.stderr.decode(errors='ignore').lower()])
 return r.stdout
def sync(ref):
 if not G.exists():
  git('init','--bare');git('remote','add','origin','https://git.tap4fun.com/x3/x3-project.git');git('config','remote.origin.promisor','true');git('config','remote.origin.partialclonefilter','blob:none')
 git('fetch','--no-tags','--depth=1','--filter=blob:none','origin',ref)
 print(git('rev-parse','FETCH_HEAD').decode(),flush=True)
if __name__=='__main__':sync(sys.argv[1])
