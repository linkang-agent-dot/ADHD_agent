from pathlib import Path
import sys,json,time,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
assert (D/'首屏修正_编译生成.json').exists()
sys.path.insert(0,'C:/x3-project/.agents/skills/DebugUtils/scripts');from _utils import http_post
def iv(t,m,kind='get',args=None,target=None,steps=None):
 p={'type':t,'member':m,'kind':kind}
 if args is not None:p['args']=args
 if target is not None:p['target']=target
 if steps is not None:p['steps']=steps
 r=http_post('http://127.0.0.1:21891/invoke',p,timeout=15);assert r.get('ok'),r;return r.get('result')
assert iv('UnityEditor.EditorApplication','isPlaying') is False
assert iv('UnityEditor.EditorUtility','scriptCompilationFailed') is False
i=iv('UnityEngine.Object','FindObjectOfType',steps=[{'member':'FindObjectOfType','kind':'call','args':['GameBootInstall.GameBoot'],'argTypes':['System.Type']},{'member':'GetInstanceID','kind':'call'}]);target={'instanceID':i}
qa=json.loads((D/'QA角色前置.json').read_text(encoding='utf-8'))
for name,value in [('env','dev'),('gameServerID',3080),('loginUuid',qa['uuid'])]:iv('GameBootInstall.GameBoot',name,'set',[value],target)
iv('UnityEditor.EditorApplication','isPlaying','set',[True])
deadline=time.monotonic()+480
while time.monotonic()<deadline:
 time.sleep(5)
 try:uid=iv('Logic.G','PlayerID');sid=iv('Logic.G','ServerID')
 except (OSError,AssertionError,json.JSONDecodeError):continue
 if uid:
  assert uid==32584 and sid==3080,('Unexpected QA identity',uid,sid)
  (D/'QA重入确认.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'uid':uid,'sid':sid,'same_QA':True,'message_version':iv('GameCommon.VersionControl','MESSAGE_VERSION')},indent=2),encoding='utf-8')
  print('SAME_QA_RESUMED',uid,sid,flush=True);break
else:raise RuntimeError('QA resume not ready; inspect actual login state')
