"""Apply only after both endpoint compilers and fresh live preconditions pass."""
from pathlib import Path
import sys,json,subprocess,os,psutil,time,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
client=json.loads((D/'接入候选编译.json').read_text(encoding='utf-8'));assert client['exit_codes']==[0,0]
server=json.loads((D/'接入候选_服务端编译.json').read_text(encoding='utf-8'));assert server['own_WT_sources_restored'] and len(server['commands'])==3 and all(x['exit']==0 for x in server['commands'])
assert len(json.loads((D/'编译输出原像.json').read_text(encoding='utf-8')))>0
assert not (P/'applied.json').exists()
def servers():
 out=[]
 for p in psutil.process_iter(['pid','name','exe']):
  try:
   x=p.info
   if any(x['name'].startswith(n) for n in ['GameServer','MapServer','CenterServer']) and x['exe'] and Path(x['exe']).is_relative_to(M/'server'):out.append(x['pid'])
  except (psutil.NoSuchProcess,psutil.AccessDenied):pass
 return out
deadline=time.time()+90
while servers() and time.time()<deadline:time.sleep(2)
assert not servers(),'Normal stop not complete; no source applied'
sys.path.insert(0,str(M/'.agents/skills/DebugUtils/scripts'))
from _utils import http_post
for member in ['isPlaying','isCompiling']:
 result=http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEditor.EditorApplication','member':member,'kind':'get'},timeout=8)
 assert result.get('ok') and result.get('result') is False,result
cmd=[sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/x3_controlled_integration.py','apply','--repo',str(M),'--out',str(P),
 '--owner-file',str(R.parents[1]/'海妖拼图_20261030/共享Unity_20261102.json'),'--session','01a1a97c-b721-7f83-8299-f789594ce6f4']
with (D/'共享源码应用.log').open('wb') as stream:p=subprocess.run(cmd,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'),stdout=stream,stderr=subprocess.STDOUT)
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'command':cmd,'exit':p.returncode,'client_frozen_tree':client['frozen_tree'],'runtime_accepted':False,'not_pushed':True}
(D/'共享源码应用回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
assert p.returncode==0,'Apply stopped; inspect log before any next write'
print('APPLIED_EXACT_REVIEWED_SOURCES',len(json.loads((P/'applied.json').read_text(encoding='utf-8'))['files']),flush=True)
