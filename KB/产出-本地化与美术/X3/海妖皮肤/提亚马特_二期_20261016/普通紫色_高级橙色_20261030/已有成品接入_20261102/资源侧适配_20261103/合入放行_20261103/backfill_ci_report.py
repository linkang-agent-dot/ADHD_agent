from pathlib import Path
import time,json,sys,subprocess,re,datetime,importlib.util
import requests
D=Path(__file__).parent
end=time.monotonic()+5400
while not (D/'jenkins_direct_exit.json').exists() and time.monotonic()<end: time.sleep(20)
log=(D/'jenkins_direct.log').read_text(encoding='utf-8',errors='replace')
m=re.search(r'^build (\d+)\s*$',log,re.M)
r={'at':datetime.datetime.now().astimezone().isoformat(),'queue':30537,'build':int(m.group(1)) if m else None,'result':None,'flow_new':False,'branch':None,'local_export_remains_success':True}
try:
 if r['build']:
  spec=importlib.util.spec_from_file_location('jk',r'C:\Users\linkang\.claude\skills\test-env-prepare-x3\scripts\jenkins_api.py');jk=importlib.util.module_from_spec(spec);spec.loader.exec_module(jk);s=requests.Session();s.auth=jk.AUTH
  url=jk.JENKINS_URL+'/job/X3导配置/'+str(r['build'])+'/'
  a=s.get(url+'api/json',timeout=30);a.raise_for_status();data=a.json()
  params={p['name']:p.get('value') for x in data.get('actions',[]) for p in x.get('parameters',[])}
  c=s.get(url+'consoleText',timeout=60);c.raise_for_status();(D/'jenkins_console.log').write_text(c.text,encoding='utf-8')
  r.update(result=data.get('result'),building=data.get('building'),branch=params.get('branch'),code_branch=params.get('code_branch'),config_source=params.get('config_source'),flow_new=bool(re.search(r'FLOW=new\b',c.text)),url=url,expected_merge_visible_in_console='4a4773c' in c.text)
  assert r['branch']==r['code_branch']=='dev_festival_11','Unexpected CI branch'
 else:r['result']='NO_BUILD_ALLOCATED_OR_MONITOR_TIMEOUT'
except Exception as e:r['error']=str(e)
(D/'ci_background_receipt.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
p=D/'release_result.json';current=json.loads(p.read_text(encoding='utf-8'));current.update(ci_build=r['build'],ci_result=r['result'],ci_flow_new=r['flow_new'],ci_background_receipt=str(D/'ci_background_receipt.json'));p.write_text(json.dumps(current,ensure_ascii=False,indent=2),encoding='utf-8')
ok=r['result']=='SUCCESS' and r['flow_new'] and r.get('branch')=='dev_festival_11'
msg='海妖!4878合入4a4773cda15afb5c4947e856bc80015a2756b3a0，本地全导exit0/556bytes已按用户要求交付。后台CI补报：queue30537/build='+str(r['build'])+'，result='+str(r['result'])+'，FLOW=new='+str(r['flow_new'])+'；branch='+str(r.get('branch'))+'。证据='+str(D/'ci_background_receipt.json')+'。此后台任务只查既有构建并写reports，没有触发新构建/主仓/Unity/master/iGame操作。'
subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a19b0d-7517-7ac2-84b5-05df12649e72','--status','完成' if ok else '已改未验','--msg',msg],check=True)
print(json.dumps(r,ensure_ascii=False))
