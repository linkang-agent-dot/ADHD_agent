"""Enter the same Editor with an explicit new local QA UUID; never saves a scene."""
from pathlib import Path
import sys,json,datetime,time
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
assert (D/'v5主界面生成.json').is_file(),'Generate the inspected main prefab first'
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts')
from _utils import http_post
base='http://127.0.0.1:21891';events=[]
def invoke(t,m=None,kind='get',args=None,target=None,steps=None,argTypes=None):
 payload={'type':t}
 if m:payload.update(member=m,kind=kind)
 if args is not None:payload['args']=args
 if target is not None:payload['target']=target
 if steps is not None:payload['steps']=steps
 if argTypes is not None:payload['argTypes']=argTypes
 result=http_post(base+'/invoke',payload,timeout=15)
 # Values here are limited to QA state/Editor properties, never auth keys.
 events.append({'at':datetime.datetime.now().astimezone().isoformat(),'type':t,'member':m,'ok':result.get('ok')})
 (D/'QA启动_操作日志.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8')
 assert result.get('ok'),result;return result.get('result')
assert invoke('UnityEngine.Application','dataPath')=='C:/x3-project/client/Assets'
assert invoke('UnityEditor.EditorApplication','isPlaying') is False
assert invoke('UnityEditor.EditorApplication','isCompiling') is False
assert invoke('UnityEditor.EditorUtility','scriptCompilationFailed') is False
assert invoke('GameCommon.VersionControl','MESSAGE_VERSION')==2655
instance=invoke('UnityEngine.Object',steps=[{'member':'FindObjectOfType','kind':'call','args':['GameBootInstall.GameBoot'],'argTypes':['System.Type']},{'member':'GetInstanceID','kind':'call'}])
assert isinstance(instance,int) and instance
target={'instanceID':instance};saved={}
for name in ['env','gameServerID','loginUuid','GateAddrs']:
 saved[name]=invoke('GameBootInstall.GameBoot',name,target=target)
original=D/'启动参数_原像.json';assert not original.exists();original.write_text(json.dumps(saved,ensure_ascii=False,indent=2),encoding='utf-8')
uuid='slot_v5_qa_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
(D/'QA角色前置.json').write_text(json.dumps({'uuid':uuid,'server':3080,'original_fast_login_not_reused':True,'scene_saved':False},ensure_ascii=False,indent=2),encoding='utf-8')
for name,value in [('env','dev'),('gameServerID',3080),('loginUuid',uuid)]:invoke('GameBootInstall.GameBoot',name,'set',[value],target=target)
if saved['GateAddrs']:
 invoke('GameBootInstall.GameBoot',target=target,steps=[{'member':'GateAddrs','kind':'get'},{'member':'Clear','kind':'call'}])
for name in ['FastLoginPlayerID','FastLoginKey','CacheAccount']:invoke('UnityEngine.PlayerPrefs','SetString','call',[name,''])
invoke('UnityEngine.PlayerPrefs','SetInt','call',['LoginFlag',0])
invoke('UnityEngine.PlayerPrefs','SetInt','call',['AccountGuard_Inited',0])
invoke('UnityEngine.PlayerPrefs','Save','call')
invoke('UnityEditor.EditorApplication','isPlaying','set',[True])
deadline=time.monotonic()+180
while time.monotonic()<deadline:
 time.sleep(5)
 try:uid=invoke('Logic.G','PlayerID');sid=invoke('Logic.G','ServerID')
 except (AssertionError,OSError,json.JSONDecodeError):continue
 if uid:
  assert sid==3080,('Foreign server; no GM allowed',uid,sid)
  (D/'QA登录确认.json').write_text(json.dumps({'uid':uid,'sid':sid,'uuid':uuid,'message_version':invoke('GameCommon.VersionControl','MESSAGE_VERSION'),'at':datetime.datetime.now().astimezone().isoformat()},ensure_ascii=False,indent=2),encoding='utf-8')
  print('NEW_LOCAL_QA_LOGIN',uid,sid,flush=True);break
else:raise SystemExit('QA login not completed; inspect real login UI/server logs before next action')
