import sys,os,pathlib,re,datetime as dt,concurrent.futures as cf,subprocess as sp
p=pathlib.Path(r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline').parent
sys.tracebacklimit=0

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
for n in [7952,7953,7633]:
 j=get('/'+str(n));print(n,j['state'],j['sha'][:11],j['target_branch'],j.get('has_conflicts'))
for ref in ['master','dev_festival',mr['sha']]:
 sha=gl._req('GET',root+'/repository/commits/'+ref)['id']
 print(ref,sha)
 for f,pat in [('ActvOnline__ActvOnline','10072161\t'),('ConstConfig__ConstCfg','CardShopShow\t'),('i18n/Text__Text','lc_minigame_get_collection_card\t')]:
  path='gdconfig/tsv/'+f+'.tsv'
  def line(r):
   v=sp.run(['git','-C','T0028','show',r+':'+path],capture_output=True)
   if v.returncode:return None
   return next((l for l in v.stdout.decode('utf8').splitlines() if l.startswith(pat)),None)
  l=line(sha)
  print(f, 'same' if l and l==line('15aa421b') else 'changed or missing',str(l)[-85:])
recent=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
ls=get('?state=opened&per_page=100')+get('?state=merged&updated_after='+recent+'&per_page=100')
print('MR',len(ls))
def check(j):
 try:
  files=get('/%s/diffs?per_page=100'%j['iid'])
  hit=[i['new_path'].split('/')[-1] for i in files if re.search('ActvOnline__ActvOnline|ConstConfig__ConstCfg|Text__Text|CardBook|FlashSale',i['new_path'])]
  if hit or re.search('鉴藏|抢购|海域藏品|CardShopShow',j['title']):print(j['iid'],j['title'][:60],hit[:5],any(re.search('10072161|CardShopShow|lc_minigame_get_collection_card',i['diff']) for i in files))
 except Exception: print('unread',j['iid'])
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(check,ls))

