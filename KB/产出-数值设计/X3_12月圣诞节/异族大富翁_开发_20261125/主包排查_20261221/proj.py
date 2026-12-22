import sys,os,re
from pathlib import Path
sys.path.insert(0,'C:/ADHD_agent/KB/产出-工具与可视化/项目工作台/X3Night')
from objects import *
refs=['16d192c47cc47f0ed64531afe55dcd33eee26e83','b7692a2e7470f8728c985b8340a76d35c3cf0500','9152db013a87413cc70f4b170ba21096d8d8512b','560f328a3a08610bae379e36410c861a8dfbe327']
root='Assets/Res/Unit/Role/MonsterMonopoly'
import requests,winreg,json,urllib.parse as up
url=git('remote','get-url','origin').decode().strip()
u=up.urlsplit(url)
assert u.hostname=='git.tap4fun.com'
base='https://'+u.hostname+'/api/v4/projects/'+up.quote(u.path.strip('/').removesuffix('.git'),safe='')
s=requests.Session()
s.headers['PRIVATE-TOKEN']=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),'GITLAB_TAP4FUN_TOKEN')[0]
def api(p,method='GET',**kw):
 r=s.request(method,base+p,timeout=30,**kw)
 if not r.ok: raise RuntimeError((r.status_code,re.sub(r'https?://\S+','***',r.text[:120])))
 return r.json()

