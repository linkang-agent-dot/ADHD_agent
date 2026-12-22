"""Load configured token without printing it; verify GitLab project access."""
from pathlib import Path
import os,json,importlib.util
P=Path(__file__).parent
def api_module():
 t=os.environ.get('GITLAB_TAP4FUN_TOKEN')
 if not t:
  import winreg
  for hive,key in [(winreg.HKEY_CURRENT_USER,'Environment'),(winreg.HKEY_LOCAL_MACHINE,r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment')]:
   try:
    with winreg.OpenKey(hive,key) as h:t=winreg.QueryValueEx(h,'GITLAB_TAP4FUN_TOKEN')[0]
   except (FileNotFoundError,OSError):continue
   if t:break
 if not t:raise RuntimeError('Configured GitLab token not found')
 os.environ['GITLAB_TAP4FUN_TOKEN']=t
 spec=importlib.util.spec_from_file_location('gitlab_mr',r'C:\ADHD_agent\KB\方法论\tools\gitlab_mr.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 return m
if __name__=='__main__':
 m=api_module();r=m._req('GET',m.API+'/projects/2859')
 assert isinstance(r,dict) and r['id']==2859
 out={'project_id':r['id'],'path':r['path_with_namespace'],'authenticated':True,'web_url':r['web_url']}
 (P/'api_preflight.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(out,ensure_ascii=False))
