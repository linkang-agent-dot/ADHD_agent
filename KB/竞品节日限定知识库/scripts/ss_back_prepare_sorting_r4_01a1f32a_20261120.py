"""Restore original sorting Start/property APIs for two fully serialized original roots only."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'UnityProjectNexgenR3';Q=E/'UnityProjectSortingR4';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not Q.exists();proof=E/'排序2/原排序字段与Renderer绑定.json';pr=read(proof);assert len(pr['records'])==2 and all(s['serialized_layer_name_overwrites_constructor_before_Start'] and s['original_fields']['m_SortingLayerName']=='BuildingLightCustom' for r in pr['records'] for s in r['scripts']);assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
for name in ['Assets','Packages','ProjectSettings','Library']:shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['caches','wrapper']:
 if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
p=Q/'Assets/Plugins/RendererSortingLayerModifier.cs';p.parent.mkdir(exist_ok=True);p.write_text('''using UnityEngine;
namespace NexgenDragon {
 [ExecuteInEditMode,RequireComponent(typeof(Renderer))]
 public class RendererSortingLayerModifier:MonoBehaviour {
  [SerializeField,HideInInspector] private string m_SortingLayerName;
  private Renderer m_Renderer;
  // Exact source components all serialize nonempty BuildingLightCustom before Start.
  // Native constructor string literal is unresolved; new-component/general constructor equivalence is outside this host scope.
  public string SortingLayerName {get{return m_SortingLayerName;}set{m_SortingLayerName=value;UpdateSortingLayer();}}
  private void Start(){UpdateSortingLayer();}
  private void InitOnce(){if(m_Renderer)return;m_Renderer=GetComponent<Renderer>();}
  private void UpdateSortingLayer(){InitOnce();if(m_Renderer)m_Renderer.sortingLayerName=m_SortingLayerName;}
 }
}
''',encoding='utf-8')
p=Q/'Assets/Preview/SsNativePlayer.cs';code=p.read_text(encoding='utf-8');anchor='foreach(var s in scripts)if(s.GetType().Assembly.GetName().Name!="Kingsgroup.NexgenDragonFramework.Runtime"||(s.GetType().FullName!="NexgenDragon.ParticleVisualEffect"&&s.GetType().FullName!="NexgenDragon.SimpleVisualEffect"))throw new Exception("Unrestored original script: "+s.GetType().FullName);';assert code.count(anchor)==1
new='''foreach(var s in scripts){var t=s.GetType();bool wrapper=t.Assembly.GetName().Name=="Kingsgroup.NexgenDragonFramework.Runtime"&&(t.FullName=="NexgenDragon.ParticleVisualEffect"||t.FullName=="NexgenDragon.SimpleVisualEffect");bool sorting=t.Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&t.FullName=="NexgenDragon.RendererSortingLayerModifier";if(!wrapper&&!sorting)throw new Exception("Unrestored original script: "+t.FullName);if(sorting){var layer=(string)t.GetProperty("SortingLayerName").GetValue(s);if(layer!="BuildingLightCustom"||!SortingLayer.layers.Any(l=>l.name==layer))throw new Exception("Original serialized sorting field/layer not in audited two-root scope");}}''';p.write_text(code.replace(anchor,new),encoding='utf-8')
p=Q/'Assets/link.xml';s=p.read_text(encoding='utf-8');assert s.count('<linker>')==1;p.write_text(s.replace('<linker>','<linker><assembly fullname="Assembly-CSharp-firstpass" preserve="all"/>'),encoding='utf-8')
p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;p.write_text(s.replace(str(P),str(Q)),encoding='utf-8');s=(E/'build_ss_nexgen_r3.ps1').read_text(encoding='utf-8-sig');assert str(P) in s;(E/'build_ss_sorting_r4.ps1').write_text(s.replace(str(P),str(Q)),encoding='utf-8-sig')
semantic=read(P/'outputs/semantic-source.json');semantic.update(at=datetime.now().astimezone().isoformat(),parent_R3_input=str(E/'原生输入/ss_back_nexgen6_r3_pixelfit/input.json'),parent_R3_input_sha256=sha(E/'原生输入/ss_back_nexgen6_r3_pixelfit/input.json'),changes_from_R3=['Restore original Assembly-CSharp-firstpass::NexgenDragon.RendererSortingLayerModifier Start→UpdateSortingLayer→InitOnce, same-object Renderer lookup, sortingLayerName setter, public property get/set from original ARM64.','Restrict sorting components to actual nonempty serialized BuildingLightCustom and original registered layer. All 4 source components overwrite constructor before Start; unresolved native constructor literal does not support any new-component/general equivalence claim.','No new source resource/component changes. Existing Nexgen wrapper and pixelFit behavior unchanged.'],sorting_source_fields=str(proof),sorting_source_fields_sha256=sha(proof),source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')});(Q/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'ss_sorting_r4','project':str(Q),'asset_free':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'launcher':str(E/'build_ss_sorting_r4.ps1'),'source_assets_unchanged':True},ensure_ascii=False))
