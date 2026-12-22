from pathlib import Path
import sys,json,time,hashlib,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
sys.path.insert(0,str(M/'.agents/skills/DebugUtils/scripts'));from _utils import http_post
def get(t,m):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=10);assert r.get('ok'),r;return r['result']
deadline=time.monotonic()+600;stable=0
while stable<2:
 try:
  busy=get('UnityEditor.EditorApplication','isCompiling') or get('UnityEditor.EditorApplication','isUpdating')
  if busy:stable=0
  else:
   assert get('UnityEditor.EditorUtility','scriptCompilationFailed') is False,'COMPILE_FAILED'
   stable+=1
 except (AssertionError,OSError,json.JSONDecodeError) as exc:
  if 'COMPILE_FAILED' in str(exc):raise
  stable=0
 assert time.monotonic()<deadline,'Automatic refresh not settled'
 if stable<2:time.sleep(5)
assert get('UnityEditor.EditorApplication','isPlaying') is False
code='''var source=UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>("Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab");
var flags=System.Reflection.BindingFlags.Static|System.Reflection.BindingFlags.NonPublic;
var builder=typeof(GameMainLogicEditor.SlotMachine.SlotMachinePrefabBuilder);
builder.GetField("sFont",flags).SetValue(null,source.GetComponentInChildren<TFW.UI.TFWText>(true).font);
builder.GetMethod("BuildV5Main",flags).Invoke(null,null);return "FIRSTSCREEN_REBUILT";'''
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
b=Bridge(port=6401,timeout=120)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/'首屏修正_生成桥回执.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
assert r.get('status')=='success' and r.get('result',{}).get('success') is True,str(r)[:1500]
rel='client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab';data=(M/rel).read_bytes();sha=hashlib.sha256(data).hexdigest()
for name in ['plan.json','applied.json']:
 p=P/name;j=json.loads(p.read_text(encoding='utf-8'));row=next(x for x in j['files'] if x['path']==rel)
 row.update(after_sha256=sha,method='Actual Unity native v5 Builder output after reviewed first-screen fixes');p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'staged'/rel).write_bytes(data);(W/rel).write_bytes(data)
(D/'首屏修正_编译生成.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'exit_code':0,'scriptCompilationFailed':False,'prefab_sha256':sha,'runtime_accepted':False},indent=2),encoding='utf-8')
print('FIRSTSCREEN_COMPILED_AND_REBUILT',sha,flush=True)
