"""Batched bridge operations on the one authorized shared Editor."""
from pathlib import Path
import sys,json,shutil,hashlib,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
action=sys.argv[1]
owner=R.parents[1]/'海妖拼图_20261030/共享Unity_20261102.json'
assert json.loads(owner.read_text(encoding='utf-8-sig'))['current_owner']=='01a1a97c-b721-7f83-8299-f789594ce6f4'
guard='if(UnityEngine.Application.dataPath.Replace("\\\\","/")!="C:/x3-project/client/Assets")throw new System.Exception("Wrong project");'
key='SlotV5.01a1a97c.RefreshHeld'
if action=='capture-hold':
 target=D/'Editor本轮原像_私有.json';assert not target.exists()
 old=R.parents[1]/'主仓合df方案_20261104/执行_20261105_批准1358/T3_1644/editor_before_resume.json'
 kinds={k:v['kind'] for k,v in json.loads(old.read_text(encoding='utf-8'))['prefs'].items()}
 prefs=''.join('prefs['+json.dumps(k)+']=new Newtonsoft.Json.Linq.JObject{["kind"]='+json.dumps(v)+',["exists"]=UnityEngine.PlayerPrefs.HasKey('+json.dumps(k)+'),["value"]=UnityEngine.PlayerPrefs.'+('GetInt' if v=='int' else 'GetString')+'('+json.dumps(k)+')};' for k,v in kinds.items())
 code=guard+'''if(UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling||UnityEditor.EditorApplication.isUpdating)throw new System.Exception("Editor busy");
var scene=UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene();if(scene.isDirty)throw new System.Exception("Scene dirty");
var root=new Newtonsoft.Json.Linq.JObject();root["project"]=UnityEngine.Application.dataPath;root["play"]=false;root["scene"]=scene.path;root["sceneDirty"]=scene.isDirty;
root["messageVersion"]=GameCommon.VersionControl.MESSAGE_VERSION;root["messageMd5"]=GameCommon.VersionControl.MESSAGE_FILE_MD5;
var prefs=new Newtonsoft.Json.Linq.JObject();'''+prefs+'''
root["prefs"]=prefs;var boot=UnityEngine.Object.FindObjectOfType<GameBootInstall.GameBoot>();var bs=new Newtonsoft.Json.Linq.JObject();
if(boot!=null){foreach(var name in new[]{"gameServerID","uuid"}){var f=boot.GetType().GetField(name,System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance);if(f!=null)bs[name]=Newtonsoft.Json.Linq.JToken.FromObject(f.GetValue(boot)??"");}}root["boot"]=bs;
var assemblies=new Newtonsoft.Json.Linq.JArray();foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){var n=a.GetName().Name;if(n=="GameMainLogic"||n=="HotFix")assemblies.Add(new Newtonsoft.Json.Linq.JObject{["name"]=n,["mvid"]=a.ManifestModule.ModuleVersionId.ToString(),["location"]=a.Location});}root["assemblies"]=assemblies;
System.IO.File.WriteAllText(@"PATH",root.ToString());if(!UnityEditor.SessionState.GetBool("KEY",false)){UnityEditor.AssetDatabase.DisallowAutoRefresh();UnityEditor.SessionState.SetBool("KEY",true);}return "SLOT_EDITOR_CAPTURED_AND_HELD";
'''.replace('PATH',target.as_posix()).replace('KEY',key)
elif action=='release':
 code=guard+'if(UnityEditor.SessionState.GetBool("KEY",false)){UnityEditor.AssetDatabase.AllowAutoRefresh();UnityEditor.SessionState.SetBool("KEY",false);}return "SLOT_REFRESH_RELEASED";'.replace('KEY',key)
elif action=='build':
 code=guard+'if(UnityEditor.EditorApplication.isPlaying||UnityEditor.EditorApplication.isCompiling)throw new System.Exception("Editor busy");GameMainLogicEditor.SlotMachine.SlotMachinePrefabBuilder.Build();return "SLOT_V5_BUILDER_DONE";'
else:raise ValueError(action)
b=Bridge(port=6401,timeout=45)
try:result=b.send({'type':'execute_code','params':{'action':'execute','code':code,'compiler':'roslyn','safety_checks':False}})
finally:b.close()
(D/(action+'_bridge.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
assert result.get('status')=='success',str(result)[:700]
data=result.get('result',result.get('data',{}));assert isinstance(data,dict) and data.get('success') is True,str(result)[:700]
if action=='capture-hold':
 assert target.is_file()
 backups=[]
 roots=[M/'client/Library/ScriptAssemblies']+[M/'server'/name/'bin/Debug/net8.0' for name in ['GameServer','GameServer.Hotfix','CenterServer','CenterServer.Hotfix','MapServer','MapServer.Hotfix']]
 for folder in roots:
  if not folder.is_dir():continue
  for f in folder.iterdir():
   if not f.is_file() or f.suffix.lower() not in ['.dll','.pdb','.json']:continue
   dest=P/'runtime_original'/f.relative_to(M);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
   backups.append({'path':f.relative_to(M).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
 (D/'编译输出原像.json').write_text(json.dumps(backups,ensure_ascii=False,indent=2),encoding='utf-8')
print('BRIDGE_BATCH_OK',action,flush=True)
