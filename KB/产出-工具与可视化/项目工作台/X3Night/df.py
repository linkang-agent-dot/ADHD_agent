import requests,winreg,os,datetime as dt
def api(project,part,**kw):
 token=os.getenv('GITLAB_TAP4FUN_TOKEN') or winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
 r=requests.get(f'https://git.tap4fun.com/api/v4/projects/{project}'+part,headers={'PRIVATE-TOKEN':token},params=kw,timeout=24)
 if r.status_code!=200:raise RuntimeError('GitLab '+str(project)+' '+str(r.status_code))
 return r.json()
