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

tips=(pathlib.Path(__file__).parent/'tips.txt').read_text().splitlines()
for n,tip in zip([7930,7947],tips):
 j=get('/'+str(n))
 print(n,j['state'],j['target_branch'],j['sha'],j['web_url'],(j.get('head_pipeline') or {}).get('web_url'),j.get('draft'),j.get('has_conflicts'))
 assert j['sha']==tip and j['state']=='opened'
