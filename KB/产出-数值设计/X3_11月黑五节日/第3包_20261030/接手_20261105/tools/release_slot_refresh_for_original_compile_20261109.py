from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109')
assert json.loads((P/'restored.json').read_text(encoding='utf-8'))['verified']
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
code='''if(UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling)throw new System.Exception("busy");if(UnityEngine.Application.dataPath!="C:/x3-project/client/Assets")throw new System.Exception("wrong project");var keys=new[]{"SlotV5.01a1a97c.RefreshHeld","X3Maintenance.01a1a97c.AutoRefreshHeld"};foreach(var k in keys)if(UnityEditor.SessionState.GetBool(k,false)){UnityEditor.AssetDatabase.AllowAutoRefresh();UnityEditor.SessionState.SetBool(k,false);}UnityEditor.AssetDatabase.Refresh();return "OWN_HOLDS_RELEASED_ORIGINAL_SOURCE_REFRESH_REQUESTED";'''
b=Bridge(port=6401,timeout=60)
try:r=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/'原源码重编_释放刷新请求.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
assert r.get('result',{}).get('success') is True,str(r)[:1600]
print('Original source refresh requested; await actual loaded protocol proof',flush=True)
