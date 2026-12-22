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
import base64,urllib.parse
for f,pat in [('gdconfig/tsv/ActvOnline__ActvOnline.tsv','10072161\t'),('gdconfig/tsv/ConstConfig__ConstCfg.tsv','CardShopShow\t'),('gdconfig/tsv/i18n/Text__Text.tsv','lc_minigame_get_collection_card\t'),('client/Assets/Scripts/UI/CardBook/UICardGetReward.cs',''),('client/Assets/Scripts/UI/CardBook/UICardBookRecycleMain.cs','')]:
 def read(r):
  if r=='master':
   raw=gl._req('GET',root+'/repository/files/'+urllib.parse.quote(f,safe='')+'?ref=7472bc1b698a009ae43e35115a97733c12cc4fbe')
   data=base64.b64decode(raw['content'])
  else:data=sp.check_output(['git','-C','T0028','show',r+':'+f])
  return [v for v in data.decode('utf8').splitlines() if v.startswith(pat)]
 a=read('15aa421b')
 print(f,len(a),[read(r)==a for r in [mr['sha'],'master','f2c2a182bc96']],flush=True)
