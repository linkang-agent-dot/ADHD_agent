"""Restore only the two proven original firstpass sorting classes; other source MBs still fail."""
import json,hashlib,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';old=E/'原生输入/ss_pixel1472_v5_1015/runtime-source';A=P/'Assets/Preview/SsNativePlayer.cs';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(A)==sha(old/'SsNativePlayer.cs');D=E/'宿主源码/v6_原排序逻辑';assert not D.exists();D.mkdir(parents=True);shutil.copyfile(A,D/'SsNativePlayer_before.cs')
folder=P/'Assets/Plugins/SSOriginalSource';assert not folder.exists();folder.mkdir(parents=True)
source='''using System;
using UnityEngine;
namespace NexgenDragon {
 // Original unpatched native bodies: InitOnce(includeInactive=true), Start and sorting setter.
 // Nonserialized counters are capture evidence only. No other original script is stubbed.
 [ExecuteInEditMode] public class RendererSortingLayerRecursiveModifier : MonoBehaviour {
  [SerializeField] string m_SortingLayerName="Default";
  Renderer[] m_Renderers;
  [NonSerialized] public int SourceStartCalls;
  public string SortingLayerName {get{return m_SortingLayerName;}set{m_SortingLayerName=value;UpdateSortingLayer();}}
  void Start(){SourceStartCalls++;UpdateSortingLayer();}
  void InitOnce(){if(m_Renderers==null)m_Renderers=GetComponentsInChildren<Renderer>(true);}
  void UpdateSortingLayer(){InitOnce();if(m_Renderers==null)return;foreach(var r in m_Renderers)r.sortingLayerName=m_SortingLayerName;}
 }
 [ExecuteInEditMode] public class RendererSortingLayerModifier : MonoBehaviour {
  [SerializeField] string m_SortingLayerName="Default";
  [SerializeField] Renderer m_Renderer;
  [NonSerialized] public int SourceStartCalls;
  public string SortingLayerName {get{return m_SortingLayerName;}set{m_SortingLayerName=value;UpdateSortingLayer();}}
  void Start(){SourceStartCalls++;UpdateSortingLayer();}
  void InitOnce(){if(!m_Renderer)m_Renderer=GetComponent<Renderer>();}
  void UpdateSortingLayer(){InitOnce();if(m_Renderer)m_Renderer.sortingLayerName=m_SortingLayerName;}
 }
}
'''
(folder/'RendererSortingOriginal.cs').write_text(source,encoding='utf-8');(D/'RendererSortingOriginal.cs').write_text(source,encoding='utf-8')
code=A.read_text(encoding='utf-8-sig');oldtext='expectedParticles,expectedAnimators,expectedSprites;';assert code.count(oldtext)==1;code=code.replace(oldtext,'expectedParticles,expectedAnimators,expectedSprites,expectedOriginalSorters;public string originalSortingLayer;')
oldtext='public List<string> pixelFitEvidence=new List<string>();';assert code.count(oldtext)==1;code=code.replace(oldtext,oldtext+'public List<string> originalSortingBindings=new List<string>();')
oldtext='actor.GetComponentsInChildren<MonoBehaviour>(true).Length!=0';assert code.count(oldtext)==1;code=code.replace(oldtext,'!SourceSortingInventoryMatches()')
anchor='  void CreateActor(){';assert code.count(anchor)==1
methods='''  bool SourceSortingInventoryMatches(){var all=actor.GetComponentsInChildren<MonoBehaviour>(true);return all.Length==cfg.expectedOriginalSorters&&all.All(m=>m!=null&&m.GetType().Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&(m.GetType().FullName=="NexgenDragon.RendererSortingLayerRecursiveModifier"||m.GetType().FullName=="NexgenDragon.RendererSortingLayerModifier"));}
  void CheckOriginalSortingBindings(){foreach(var m in actor.GetComponentsInChildren<MonoBehaviour>(true)){var t=m.GetType();string layer=(string)t.GetProperty("SortingLayerName").GetValue(m,null);int started=(int)t.GetField("SourceStartCalls").GetValue(m);if(layer!=cfg.originalSortingLayer)throw new Exception("Original sorting field binding mismatch");int renderers=0;if(m.isActiveAndEnabled){if(started<1)throw new Exception("Original sorting Start not executed");if(t.Name=="RendererSortingLayerRecursiveModifier"){var rs=(Renderer[])t.GetField("m_Renderers",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(m);if(rs==null||rs.Length!=m.GetComponentsInChildren<Renderer>(true).Length||rs.Any(r=>r.sortingLayerName!=layer))throw new Exception("Original recursive sorting binding mismatch");renderers=rs.Length;}else{var r=(Renderer)t.GetField("m_Renderer",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic).GetValue(m);if(r!=null&&r.sortingLayerName!=layer)throw new Exception("Original renderer sorting binding mismatch");renderers=r==null?0:1;}}string proof=PathOf(m.transform)+" | "+t.Assembly.GetName().Name+" | "+t.FullName+" | sourceLayer="+layer+" | originalStartCalls="+started+" | renderers="+renderers+" | active="+m.isActiveAndEnabled;if(!ev.originalSortingBindings.Contains(proof))ev.originalSortingBindings.Add(proof);}}
'''
code=code.replace(anchor,methods+anchor)
for oldtext,newtext in [('CheckMaterials();var tex=ReadOriginalPixels();','CheckMaterials();CheckOriginalSortingBindings();var tex=ReadOriginalPixels();'),('CheckMaterials();CheckEdges();string file=','CheckMaterials();CheckOriginalSortingBindings();CheckEdges();string file=')]:
 assert code.count(oldtext)==1;code=code.replace(oldtext,newtext)
A.write_text(code,encoding='utf-8');shutil.copyfile(A,D/'SsNativePlayer.cs');B=P/'Assets/Editor/SsNativeBuild.cs';build=B.read_text(encoding='utf-8-sig');assert sha(B)==sha(old/'SsNativeBuild.cs');shutil.copyfile(B,D/'SsNativeBuild_before.cs');build=build.replace('outputs/v5/SsOriginalCapture_v5.apk','outputs/v6/SsOriginalCapture_v6.apk').replace('outputs/v5/build-result.json','outputs/v6/build-result.json').replace('bundleVersion="0.5.0"','bundleVersion="0.6.0"').replace('bundleVersionCode=5;','bundleVersionCode=6;');B.write_text(build,encoding='utf-8');shutil.copyfile(B,D/'SsNativeBuild.cs')
out=P/'outputs/v6';out.mkdir();prep=json.loads((P/'outputs/v5/android-prepared.json').read_text(encoding='utf-8-sig'));prep.update(runtime_version='v6',source_change='Only original native firstpass sorting classes restored with source field and per-frame callback/layer binding checks. All other MonoBehaviours including NightElement/ParticleVisualEffect/SimpleVisualEffect remain unsupported.');(out/'android-prepared.json').write_text(json.dumps(prep,ensure_ascii=False,indent=2),encoding='utf-8');script=(E/'build_ss_host_v5.ps1').read_text(encoding='utf-8-sig');assert "'outputs/v5'" in script;script=script.replace("'outputs/v5'","'outputs/v6'");(E/'build_ss_host_v6.ps1').write_text(script,encoding='utf-8-sig');print(json.dumps({'project':str(P),'source_backup':str(D),'original_scripts_stubbed':False},ensure_ascii=False))
