from helper import *
sys.path.insert(0,str(p.parents[1]/'方法论/tools'))
import winreg
key='GITLAB_TAP4FUN_TOKEN'
if not os.getenv(key):os.environ[key]=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),key)[0]
import gitlab_mr as gl,datetime as dt,concurrent.futures as cf
base=gl.API+'/projects/2859/merge_requests'
get=lambda s:gl._req('GET',base+s)
mr=get('/7930')
print(mr['state'],mr['sha'],mr['source_branch'],mr['web_url'],(mr.get('head_pipeline') or {}).get('web_url'),flush=True)


root=base.split('/merge_requests')[0]
now=dt.datetime.now(dt.timezone.utc)
for i in get('?scope=all&search=%E5%85%B8%E8%97%8F%E8%BF%94%E5%9C%BA&per_page=100'):
 print(i['iid'],i['state'],i['title'][:55])
 for msg in [i.get('description') or '']+[j['body'] for j in get('/%s/notes?per_page=100'%i['iid']) if not j['system']]:
  for line in msg.splitlines():
   if re.search('回收|10钻|10 钻|30003|2026510|批准',line) and not re.search('token|http|key',line,re.I):print(line[:145])
