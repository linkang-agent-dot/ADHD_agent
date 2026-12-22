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
print('df',[(i['iid'],i['state'],i['target_branch']) for i in gl._req('GET',root+'/repository/commits/45070e5c200/merge_requests')],flush=True)
ids=[]
for q in ['state=opened','state=merged&updated_after='+(now-dt.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')]:
 for page in range(1,12):
  rows=get('?'+q+'&per_page=100&page='+str(page))
  for j in rows:
   if j['iid']!=7930:ids.append(j)
  if len(rows)<100: break
print('MRs',len(ids),flush=True)
def inspect(j):
 try:
  diff=get('/%s/diffs?per_page=100'%j['iid'])
  hits=[i for i in diff if i['new_path'].endswith(('ActivityMeta.PayGachaTier.cs','StorageMeta.Endow.cs','ActvOnline__ActvOnline.tsv','i18n/Text__Text.tsv'))]
  if hits or re.search('典藏返场|PayGachaTier|106903|C040',j['title']):
   print(j['iid'],j['title'],[(i['new_path'].split('/')[-1],'106903' in i['diff']) for i in hits],flush=True)
 except Exception as ex: print(j['iid'],type(ex).__name__)
with cf.ThreadPoolExecutor(6) as pool:list(pool.map(inspect,ids))
