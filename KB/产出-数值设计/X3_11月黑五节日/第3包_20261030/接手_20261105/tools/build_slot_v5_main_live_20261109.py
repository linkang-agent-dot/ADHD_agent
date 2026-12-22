"""Generate only the inspected main prefab, preserving existing independent pages."""
from pathlib import Path
import json,sys,hashlib,shutil,subprocess,datetime,time
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
sys.path.insert(0,str(M/'.agents/skills/DebugUtils/scripts'))
from _utils import http_post
def get(t,m):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=10);assert r.get('ok'),r;return r.get('result')
deadline=time.monotonic()+480;stable=0;observations=[];last=None
while stable<2:
 try:
  assert get('UnityEngine.Application','dataPath')=='C:/x3-project/client/Assets','Wrong project'
  compiling=get('UnityEditor.EditorApplication','isCompiling');updating=get('UnityEditor.EditorApplication','isUpdating')
  if compiling or updating:stable=0;state='automatic compilation/import in progress'
  else:
   assert get('UnityEditor.EditorUtility','scriptCompilationFailed') is False,'Actual Unity compile failed'
   stable+=1;state='stable '+str(stable)
 except (AssertionError,OSError,json.JSONDecodeError) as exc:
  if 'Actual Unity compile failed' in str(exc) or 'wrong project' in str(exc).lower():raise
  stable=0;state='domain reload bridge temporarily unavailable'
 if state!=last:
  observations.append({'at':datetime.datetime.now().astimezone().isoformat(),'state':state})
  (D/'Unity自动编译收敛.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2),encoding='utf-8');print(state,flush=True);last=state
 assert time.monotonic()<deadline,'Automatic refresh did not settle; no new compile was requested'
 if stable<2:time.sleep(3)
assert get('GameCommon.VersionControl','MESSAGE_VERSION')==2655
assert get('GameCommon.VersionControl','MESSAGE_FILE_MD5')=='D618C021EC51B41B9AB34112D897FC0F'
(D/'Unity编译后确认.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'exit_code':0,'isCompiling':False,'scriptCompilationFailed':False,'loaded_version':2655,'loaded_md5':'D618C021EC51B41B9AB34112D897FC0F','note':'Actual live assembly confirmed after the original recompile transport request timed out'},ensure_ascii=False,indent=2),encoding='utf-8')
rel='client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab';dest=M/rel
before=dest.read_bytes();assert not (P/'builder_before.prefab').exists();(P/'builder_before.prefab').write_bytes(before)
code='''if(UnityEngine.Application.dataPath.Replace("\\\\","/")!="C:/x3-project/client/Assets"||UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling)throw new System.Exception("Wrong/busy Editor");
var source=UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>("Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab");
if(source==null)throw new System.Exception("Existing R6 main prefab missing");
var flags=System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic;
var builder=typeof(GameMainLogicEditor.SlotMachine.SlotMachinePrefabBuilder);
builder.GetField("sFont",flags).SetValue(null,source.GetComponentInChildren<TFW.UI.TFWText>(true).font);
builder.GetMethod("BuildV5Main",flags).Invoke(null,null);
return "SLOT_V5_MAIN_GENERATED";'''
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
b=Bridge(port=6401,timeout=120)
try:response=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/'v5主界面生成_桥回执.json').write_text(json.dumps(response,ensure_ascii=False,indent=2),encoding='utf-8')
assert response.get('status')=='success',str(response)[:1000]
inner=response.get('result',response.get('data',{}));assert inner.get('success') is True,str(response)[:1000]
after=dest.read_bytes();assert after!=before and b'm_Name: StageBar' in after
sha=hashlib.sha256(after).hexdigest()
for name in ['applied.json','plan.json']:
 path=P/name;j=json.loads(path.read_text(encoding='utf-8'));row=next(x for x in j['files'] if x['path']==rel)
 row.update(after_sha256=sha,method='Reviewed live Unity BuildV5Main output, using existing native prefab font')
 j.setdefault('owned_editor_generation',[]).append({'path':rel,'sha256':sha,'at':datetime.datetime.now().astimezone().isoformat()})
 path.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'staged'/rel).write_bytes(after)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
shutil.copyfile(dest,W/rel)
(D/'v5主界面生成.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'prefab_sha256':sha,'only_main_prefab_generated':True,'own_WT_updated':True,'other_pages_regenerated':False,'runtime_accepted':False},indent=2),encoding='utf-8')
print('V5_MAIN_PREFAB_GENERATED',sha,flush=True)
