"""Use the existing Editor HTTP bridge after import; no refresh/code compilation."""
import datetime,json,os,re,subprocess,sys,time,urllib.request
from pathlib import Path
S=Path(__file__).parent;R=Path(r'C:\x3-project')
p=json.loads((S/'runtime_profile.json').read_text(encoding='utf-8'))
PORT=None
sys.path.insert(0,str(R/'.agents/skills/DebugUtils/scripts'))
from client import probe_editor
from _utils import CANDIDATE_EDITOR_PORTS
events=json.loads((S/'http_login_events.json').read_text(encoding='utf-8')) if (S/'http_login_events.json').exists() else []
def guard():
 assert json.loads(Path(p['owner_file']).read_text(encoding='utf-8-sig'))['current_owner']=='01a1a18e'
def record(label,result):
 events.append({'at':datetime.datetime.now().astimezone().isoformat(),'label':label,'result':result})
 (S/'http_login_events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 print(label,str(result)[:700],flush=True)
def invoke(payload,label,timeout=20):
 guard();assert PORT is not None;request=urllib.request.Request('http://127.0.0.1:'+str(PORT)+'/invoke',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(request,timeout=timeout) as response:r=json.loads(response.read())
 record(label,r);assert r.get('ok'),r
 return r['result']
def get(t,m,label=None):return invoke({'type':t,'member':m,'kind':'get'},label or m)
def locate_bridge(deadline):
 global PORT
 PORT=None
 while PORT is None and time.time()<deadline:
  guard()
  for candidate in CANDIDATE_EDITOR_PORTS:
   info=probe_editor('127.0.0.1',candidate,timeout=4)
   if info and os.path.normcase(os.path.abspath(info['project_path']))==os.path.normcase(str((R/'client/Assets').resolve())):
    PORT=candidate;record('exact_project_bridge',info);break
  if PORT is None:
   record('waiting_exact_project_bridge_reload',True);time.sleep(5)
 assert PORT is not None,'current main Editor bridge unavailable; do not use a different project'
guard()
title=subprocess.check_output(['pwsh','-NoProfile','-Command','(Get-Process -Id 74472).MainWindowTitle']).decode('utf-8','replace').strip()
assert 'Importing' not in title and 'Compiling' not in title,title
locate_bridge(time.time()+480)
assert not get('UnityEditor.EditorApplication','isPlaying')
compile_deadline=time.time()+480
while True:
 try:
  updating=get('UnityEditor.EditorApplication','isUpdating')
  compiling=get('UnityEditor.EditorApplication','isCompiling')
 except (OSError,json.JSONDecodeError) as exc:
  record('read_interrupted_during_domain_reload',type(exc).__name__)
  locate_bridge(compile_deadline);continue
 if not updating and not compiling:break
 assert time.time()<compile_deadline,'ongoing compilation/import; no Play requested'
 time.sleep(5)
assert not get('UnityEditor.EditorUtility','scriptCompilationFailed')
actual_version=get('GameCommon.VersionControl','MESSAGE_VERSION')
source=(R/'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs').read_text(encoding='utf-8-sig')
expected=int(re.search(r'MESSAGE_VERSION\s*=\s*(\d+)',source)[1]);assert actual_version==expected==2654
md5=get('GameCommon.VersionControl','MESSAGE_FILE_MD5');assert md5==re.search(r'MESSAGE_FILE_MD5\s*=\s*"([^"]+)"',source)[1]
# Current native object is found through the bridge, never a guessed instance ID.
instance=invoke({'type':'UnityEngine.Object','steps':[{'member':'FindObjectOfType','kind':'call','args':['GameBootInstall.GameBoot'],'argTypes':['System.Type']},{'member':'GetInstanceID','kind':'call'}]},'find_boot_instance')
assert isinstance(instance,int) and instance!=0
invoke({'type':'GameBootInstall.GameBoot','target':{'instanceID':instance},'member':'gameServerID','kind':'set','args':[3080]},'boot_server_memory_only')
invoke({'type':'UnityEditor.EditorApplication','member':'isPlaying','kind':'set','args':[True]},'enter_play')
deadline=time.time()+240;uid=sid=0
while time.time()<deadline:
 time.sleep(5)
 try:
  uid=get('Logic.G','PlayerID','uid_probe');sid=get('Logic.G','ServerID','sid_probe')
 except Exception as e:
  record('probe_pending',str(e));continue
 if uid==30978 and sid==3080:break
assert uid==30978 and sid==3080,{'uid':uid,'sid':sid}
assert get('GameCommon.VersionControl','MESSAGE_VERSION','loaded_version_after_login')==expected
state={'uid':uid,'sid':sid,'version':expected,'md5':md5,'at':datetime.datetime.now().astimezone().isoformat(),'proof':'fresh domain loaded protocol + true Play + fresh uid/sid'}
(S/'login_verified_http.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
time.sleep(15)
shot=S/'login_30978_3080.png';assert not shot.exists()
invoke({'type':'UnityEngine.ScreenCapture','member':'CaptureScreenshot','kind':'call','args':[str(shot),1],'argTypes':['System.String','System.Int32']},'capture_game_view')
deadline=time.time()+30
while time.time()<deadline and (not shot.exists() or shot.stat().st_size==0):time.sleep(1)
assert shot.exists() and shot.stat().st_size>0,'screenshot not written'
print('LOGIN_AND_FRAME_VERIFIED',json.dumps(state),flush=True)
