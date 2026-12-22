from pathlib import Path
import json,sys,time,urllib.request
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent
lease=json.loads((r/'unity-lease.json').read_text(encoding='utf-8'));assert lease.get('granted') is True and Path(lease['handoff_evidence']).is_file()
assert lease.get('handoff_from')in ['linkang-fd','fd','leader']and lease.get('session')=='01a1e214-594f-78f0-896f-df9e2101104b'
restore='--restore'in sys.argv
baseline=json.loads((r/'baseline-runtime.json').read_text(encoding='utf-8'))['result']['data']['result'] if restore else None
restore_stopped=restore and not baseline['play']
if restore:assert json.loads((r/'runtime-restored.json').read_text(encoding='utf-8'))['all_byte_exact']
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
try:
 request=urllib.request.Request('http://127.0.0.1:21891/invoke',data=json.dumps({'type':'UnityEditor.AssetDatabase','member':'Refresh','kind':'call','args':[]}).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(request,timeout=10)as response:print('Asset refresh:',response.read().decode('utf-8')[:300],flush=True)
except OSError:print('Refresh is reloading; wait for actual assembly state.',flush=True)
deadline=time.monotonic()+360;last=None
while time.monotonic()<deadline:
 try:
  bridge=Bridge(port=6401,timeout=8)
  try:
   code='''if(UnityEngine.Application.dataPath.Replace((char)92,(char)47)!="C:/x3-project/client/Assets")throw new System.Exception("Wrong project");var assembly=typeof(UI.UIActivityFishGame).Assembly;var warning=assembly.GetType("UI.FishingGameRarityWarning");var field=typeof(UI.UIActivityFishGame).GetField("mRarityWarning",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic);var limit=warning?.GetField("MAX_WARNING_STRIPES",System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic);var ready='''+('warning==null&&field==null'if restore else'warning!=null&&field!=null&&limit!=null&&(int)limit.GetRawConstantValue()==64&&warning.GetMethod("Show",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetParameters().Length==2')+(';'if restore_stopped else''';if(ready&&!UnityEditor.EditorApplication.isCompiling){if(UnityEditor.EditorApplication.isPaused)UnityEditor.EditorApplication.isPaused=false;if(!UnityEditor.EditorApplication.isPlaying)UnityEditor.EditorApplication.isPlaying=true;}''')+'''var uiReady=false;if(UnityEngine.Application.isPlaying&&Logic.G.PlayerID>0){var main=UI.WndMgr.Get<UI.UIMain>();uiReady=main!=null&&main.IsActive;}return new{ready,uiReady,play=UnityEditor.EditorApplication.isPlaying,compiling=UnityEditor.EditorApplication.isCompiling,failed=UnityEditor.EditorUtility.scriptCompilationFailed,uid=Logic.G.PlayerID,sid=Logic.G.ServerID,mvid=assembly.ManifestModule.ModuleVersionId.ToString()};'''
   result=bridge.send({'type':'execute_code','params':{'action':'execute','safety_checks':False,'code':code}})
  finally:bridge.close()
  assert result.get('result',{}).get('success'),result
  state=result['result']['data']['result']
  if state!=last:print(json.dumps(state),flush=True);last=state
  assert not state['failed'],'Shared Unity compilation failed'
  if state['ready']and not state['compiling']and ((restore_stopped and not state['play'])or(state['play']and state['uiReady']and state['uid']==32693 and state['sid']==3080)):
   (r/('restored-ready.json'if restore else'runtime-ready.json')).write_text(json.dumps(state,indent=2),encoding='utf-8');break
 except (OSError,TimeoutError):
  if last!='reload':print('Waiting for domain reload',flush=True);last='reload'
 time.sleep(4)
else:raise RuntimeError('Shared Unity did not reach verified QA state within6min; do not force restart.')
