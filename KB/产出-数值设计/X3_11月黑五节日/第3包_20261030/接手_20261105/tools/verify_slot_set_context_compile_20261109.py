from pathlib import Path
import sys,json,time,datetime,hashlib
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';M=Path('C:/x3-project');sys.path.insert(0,str(M/'.agents/skills/DebugUtils/scripts'));from _utils import http_post
def get(t,m):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=10);assert r.get('ok'),r;return r['result']
deadline=time.monotonic()+600;stable=0
while stable<2:
 try:
  if get('UnityEditor.EditorApplication','isCompiling') or get('UnityEditor.EditorApplication','isUpdating'):stable=0
  else:
   assert get('UnityEditor.EditorUtility','scriptCompilationFailed') is False,'ACTUAL_COMPILE_FAILED';stable+=1
 except (OSError,AssertionError,json.JSONDecodeError) as e:
  if 'ACTUAL_COMPILE_FAILED' in str(e):raise
  stable=0
 assert time.monotonic()<deadline,'Automatic compile did not settle'
 if stable<2:time.sleep(5)
assert get('UnityEditor.EditorApplication','isPlaying') is False
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
code='''if(typeof(UI.UIHeroSupremeSetPopData).GetField("partSourceKeys")==null||typeof(UI.UIHeroSupremeSetPop).GetMethod("Open").GetParameters().Length!=2)throw new System.Exception("New source context assembly not loaded");return typeof(UI.UISlotMachine).Assembly.ManifestModule.ModuleVersionId.ToString();'''
b=Bridge(port=6401,timeout=60)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/'套装来源修正_编译桥回执.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1500]
sources={p:hashlib.sha256((M/p).read_bytes()).hexdigest() for p in ['client/Assets/Scripts/UI/Hero/UIHeroSupremeSetPop.cs','client/Assets/Scripts/UI/SlotMachine/UISlotMachine.V5.cs']}
(D/'套装来源修正_实际编译.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'exit_code':0,'scriptCompilationFailed':False,'new_context_type_loaded':True,'MVID':r['result']['data']['result'],'sources':sources,'message_version':get('GameCommon.VersionControl','MESSAGE_VERSION')},ensure_ascii=False,indent=2),encoding='utf-8')
print('SET_SOURCE_ACTUAL_COMPILE_0_ERRORS',flush=True)
