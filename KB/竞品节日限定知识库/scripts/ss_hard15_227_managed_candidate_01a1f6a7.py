"""Build a bounded original227 component candidate locally, without Unity/cache rebuild.
No APK/native submission, no change to original bundles or the frozen R14b.
"""
import json,hashlib,zipfile,shutil,os,subprocess,sys
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');H=D/'原生输入/ss_hard_first10_r14b_2355';T=D/'原组件候选227_R15r2';assert not T.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert shutil.disk_usage('D:/').free>5*2**30+180*2**20
T.mkdir();src=T/'runtime-source';shutil.copytree(H/'runtime-source',src);refs=T/'managed-original';refs.mkdir();built=T/'managed-built';built.mkdir()
with zipfile.ZipFile(H/'SsOriginalCapture.apk') as z:
 for n in z.namelist():
  if n.startswith('assets/bin/Data/Managed/') and n.endswith('.dll'):
   assert n.count('/')==4;native=refs/Path(n).name;native.write_bytes(z.read(n))
base='''using UnityEngine;
namespace NexgenDragon {
 // Original NexgenBehaviour constructor A98E6B0 is an8-byte MonoBehaviour tailcall.
 public interface IObject { void Release(); }
 public abstract class NexgenBehaviour : MonoBehaviour,IObject {
  protected NexgenBehaviour() : base() {} public abstract void Release();
 }
}
'''
(src/'Nexgen/NexgenBehaviourOriginal.cs').write_text(base,encoding='utf-8')
component='''using System;
using System.Collections.Generic;
using UnityEngine;
namespace NexgenDragon {
 // Original constructor47EB7D0 allocates the dictionary; no Awake/OnEnable/Start exists.
 // Explicit material replacement/cache methods are outside this default-preview scope:
 // they fail closed, rather than pretending to implement CommonMaterialCache/world calls.
 public class SharedMaterialSaver : NexgenBehaviour {
  private string _commonGray;
  private Dictionary<Renderer,Material> rendererMaterials=new Dictionary<Renderer,Material>();
  public static int ConstructorCalls,InitCalls,RestoreCalls,ReplaceCalls,ReleaseCalls,DestroyCalls,RejectedCalls;
  public SharedMaterialSaver(){ConstructorCalls++;}
  static void Reject(string n){RejectedCalls++;throw new NotSupportedException("Original SharedMaterialSaver explicit "+n+" branch not restored");}
  public void Init(){InitCalls++;Reject("Init");}
  public void RestoreMaterials(){RestoreCalls++;Reject("RestoreMaterials");}
  public void ReplaceMaterial(string materialPath,string ignoreTag=null){ReplaceCalls++;Reject("ReplaceMaterial");}
  // Unpatched original47EB4C0 returns immediately. This is a proved RET, not a dummy.
  public override void Release(){ReleaseCalls++;}
  // Original47EB470 calls the virtual Release slot.
  protected void OnDestroy(){DestroyCalls++;Release();}
  public void ValidateOriginalDefault(){if(_commonGray!=null||rendererMaterials==null||rendererMaterials.Count!=0||InitCalls!=0||RestoreCalls!=0||ReplaceCalls!=0||RejectedCalls!=0)throw new Exception("Original material-cache default branch changed");}
  public string OriginalState(){return "cache="+(rendererMaterials==null?-1:rendererMaterials.Count)+" | commonGray="+(_commonGray??"<null>")+" | active="+gameObject.activeInHierarchy;}
 }
 [ExecuteInEditMode]
 public class RendererSortingLayerRecursiveModifier : MonoBehaviour {
  [SerializeField] private string m_SortingLayerName="Default";
  private Renderer[] m_Renderers;
  public static int StartCalls,InitCalls,UpdateCalls;
  public bool WasStarted {get;private set;}
  public string SortingLayerName {get{return m_SortingLayerName;}set{m_SortingLayerName=value;UpdateSortingLayer();}}
  // Original4844854 includes inactive children and caches only when null.
  private void InitOnce(){if(m_Renderers==null){InitCalls++;m_Renderers=GetComponentsInChildren<Renderer>(true);}}
  // Original48447A4 applies the exact serialized layer to every cached Renderer.
  private void UpdateSortingLayer(){UpdateCalls++;InitOnce();foreach(var r in m_Renderers)r.sortingLayerName=m_SortingLayerName;}
  private void Start(){WasStarted=true;StartCalls++;UpdateSortingLayer();}
  public int CachedRenderers {get{return m_Renderers==null?-1:m_Renderers.Length;}}
  public void ValidateOriginalDefault(string layer,int count,bool requireStarted){if(m_SortingLayerName!=layer)throw new Exception("Original recursive sorting field changed");if(requireStarted&&!WasStarted)throw new Exception("Original recursive sorting Start not called");if(WasStarted&&(m_Renderers==null||m_Renderers.Length!=count||Array.Exists(m_Renderers,r=>r==null||r.sortingLayerName!=layer)))throw new Exception("Original recursive sorting native state differs");}
 }
}
'''
(src/'Plugins/OriginalSharedMaterialAndRecursiveSorting.cs').write_text(component,encoding='utf-8')
p=src/'Preview/SsNativePlayer.cs';code=p.read_text(encoding='utf-8-sig')
def replace(a,b):
 global code
 assert code.count(a)==1,a;code=code.replace(a,b)
replace(' [Serializable] public class Request {',' [Serializable] public class RecursiveSortingSource {public string path,sortingLayer;public int rendererCount;public bool scriptEnabled;}\n [Serializable] public class Request {public string[] sourceDefaultMaterialSavers;public RecursiveSortingSource[] sourceRecursiveSorting;')
replace(' [Serializable] public class Evidence {',' [Serializable] public class Evidence {public int materialSaverConstruct,materialSaverInit,materialSaverRestore,materialSaverReplace,materialSaverRejected,recursiveSortStart,recursiveSortInit,recursiveSortUpdate;public string[] originalMaterialSaverStates,originalRecursiveSortingStates;')
replace('  Request cfg;Evidence ev=', '  int originalActorCreationFrame;\n  Request cfg;Evidence ev=')
replace('actor=Instantiate(original);ev.rootName=', 'actor=Instantiate(original);originalActorCreationFrame=Time.frameCount;ev.rootName=')
replace('if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData&&!u2d&&!inactiveSortingOrder)', 'bool materialSaver=t.Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&t.FullName=="NexgenDragon.SharedMaterialSaver";bool recursiveSorting=t.Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&t.FullName=="NexgenDragon.RendererSortingLayerRecursiveModifier";if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData&&!u2d&&!inactiveSortingOrder&&!materialSaver&&!recursiveSorting)')
replace('void CheckMaterials(){ValidateOriginalInactiveU2D();','void CheckMaterials(){ValidateOriginalDefaultMaterialAndSorting();ValidateOriginalInactiveU2D();')
anchor='  void ValidateOriginalInactiveU2D(){'
gate='''  string OriginalSourcePath(Transform t){return PathOf(t).Replace("(Clone)","");}
  void ValidateOriginalDefaultMaterialAndSorting(){
   if(actor==null)return;
   var savers=actor.GetComponentsInChildren<NexgenDragon.SharedMaterialSaver>(true);
   var paths=cfg.sourceDefaultMaterialSavers??new string[0];
   if(savers.Length!=paths.Length)throw new Exception("Original material-saver inventory not declared");
   foreach(var s in savers){if(!paths.Contains(OriginalSourcePath(s.transform)))throw new Exception("Original material-saver source path differs");s.ValidateOriginalDefault();}
   var sorters=actor.GetComponentsInChildren<NexgenDragon.RendererSortingLayerRecursiveModifier>(true);
   var specs=cfg.sourceRecursiveSorting??new RecursiveSortingSource[0];
   if(sorters.Length!=specs.Length)throw new Exception("Original recursive sorting inventory not declared");
   foreach(var s in sorters){var q=specs.Single(x=>x.path==OriginalSourcePath(s.transform));if(s.enabled!=q.scriptEnabled||!SortingLayer.layers.Any(x=>x.name==q.sortingLayer))throw new Exception("Original recursive sorting enabled/layer mismatch");s.ValidateOriginalDefault(q.sortingLayer,q.rendererCount,s.enabled&&s.gameObject.activeInHierarchy&&Time.frameCount>originalActorCreationFrame);}
  }
'''
replace(anchor,gate+anchor)
replace('  void Save(){','''  void Save(){
   ev.materialSaverConstruct=NexgenDragon.SharedMaterialSaver.ConstructorCalls;ev.materialSaverInit=NexgenDragon.SharedMaterialSaver.InitCalls;ev.materialSaverRestore=NexgenDragon.SharedMaterialSaver.RestoreCalls;ev.materialSaverReplace=NexgenDragon.SharedMaterialSaver.ReplaceCalls;ev.materialSaverRejected=NexgenDragon.SharedMaterialSaver.RejectedCalls;ev.recursiveSortStart=NexgenDragon.RendererSortingLayerRecursiveModifier.StartCalls;ev.recursiveSortInit=NexgenDragon.RendererSortingLayerRecursiveModifier.InitCalls;ev.recursiveSortUpdate=NexgenDragon.RendererSortingLayerRecursiveModifier.UpdateCalls;
   if(actor!=null){ev.originalMaterialSaverStates=actor.GetComponentsInChildren<NexgenDragon.SharedMaterialSaver>(true).Select(s=>OriginalSourcePath(s.transform)+" | "+s.OriginalState()).ToArray();ev.originalRecursiveSortingStates=actor.GetComponentsInChildren<NexgenDragon.RendererSortingLayerRecursiveModifier>(true).Select(s=>OriginalSourcePath(s.transform)+" | layer="+s.SortingLayerName+" | started="+s.WasStarted+" | renderers="+s.CachedRenderers).ToArray();}
''')
p.write_text(code,encoding='utf-8')
csc=Path('C:/Program Files/dotnet/sdk/8.0.419/Roslyn/bincore/csc.dll');assert csc.is_file();framework='Kingsgroup.NexgenDragonFramework.Runtime.dll';first='Assembly-CSharp-firstpass.dll';main='Assembly-CSharp.dll';exclude={framework,first,main};references=[p for p in refs.glob('*.dll') if p.name not in exclude]
env=dict(os.environ,DOTNET_SKIP_FIRST_TIME_EXPERIENCE='1',DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_CLI_HOME=str(T/'dotnet-home'),TEMP=str(T/'temp'),TMP=str(T/'temp'));Path(env['TEMP']).mkdir()
builds=[]
for name,files,extra in [(framework,list((src/'Nexgen').glob('*.cs')),[]),(first,list((src/'Plugins').glob('*.cs')),[built/framework]),(main,[*src.glob('*.cs'),*(src/'Preview').glob('*.cs')],[built/framework,built/first])]:
 args=['dotnet',str(csc),'/nologo','/target:library','/nostdlib+','/langversion:latest','/optimize+','/define:UNITY_ANDROID','/out:'+str(built/name),*['/reference:'+str(p) for p in references+extra],*[str(p) for p in files]]
 r=subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',env=env);(T/(name+'.compile.log')).write_text(r.stdout+r.stderr,encoding='utf-8');builds.append(dict(assembly=name,exit_code=r.returncode,files=[str(p.relative_to(src)) for p in files],argv=args));assert r.returncode==0,(name,r.stdout[-4000:],r.stderr[-1000:])
proof=dict(at=datetime.now().astimezone().isoformat(),scope='Original SharedMaterialSaver untouched-default constructor/destruction and recursive sorting branch; no world replacement/cache API or ILFix patch equivalence',base_APK=str(H/'SsOriginalCapture.apk'),base_APK_sha256=sha(H/'SsOriginalCapture.apk'),original_bundles_changed=False,frozen_R14b_changed=False,compiled_assemblies=[dict(name=r['assembly'],sha256=sha(built/r['assembly']),exit_code=r['exit_code']) for r in builds],source_files={str(p.relative_to(src)):sha(p) for p in src.rglob('*.cs')},builds=builds,APK_repacked=False,native_validation_completed=False,qualified=False,new_AWM_jobs=0,no_Unity_process_started=True,world_default_material_calls_must_be_zero=True)
(T/'编译候选回执.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in proof.items() if k not in ['source_files','builds']},ensure_ascii=False))
