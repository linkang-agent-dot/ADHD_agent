"""Keep failed R14 intact; add original missing SortingOrder and exact inactive HUD scope."""
import json,shutil,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=D/'UnityProjectU2DInactiveR14';backup=D/'冻结宿主_R14_before_order_r14b';assert not backup.exists();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
backup.mkdir();shutil.copytree(P/'Assets',backup/'Assets');shutil.copytree(P/'outputs',backup/'outputs');shutil.copytree(P/'Packages',backup/'Packages');shutil.copytree(P/'ProjectSettings',backup/'ProjectSettings')
shutil.copyfile(S/'ss_back_sorting_order_original_01a1f32a.cs',P/'Assets/Plugins/RendererSortingOrderModifier.cs')
p=P/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8')
old='public U2DSourceNode[] sourceInactiveU2D;';assert s.count(old)==1;s=s.replace(old,'public U2DSourceNode[] sourceInactiveU2D,sourceInactiveSorting;')
old='public string[] originalU2DStates;';assert s.count(old)==1;s=s.replace(old,old+'public int originalSortingOrderStartCalls,originalSortingOrderUpdateCalls;public string[] originalInactiveSortingStates;')
old='if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData&&!u2d)';assert s.count(old)==1
new='bool inactiveSortingOrder=t.Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&t.FullName=="NexgenDragon.RendererSortingOrderModifier"&&cfg.sourceInactiveU2D!=null&&cfg.sourceInactiveU2D.Length>0;if(inactiveSortingOrder&&s.gameObject.activeInHierarchy)throw new Exception("Source inactive sorting order became active");if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData&&!u2d&&!inactiveSortingOrder)';s=s.replace(old,new)
old='if(sorting){var layer=(string)t.GetProperty("SortingLayerName").GetValue(s);if(layer!="BuildingLightCustom"||!SortingLayer.layers.Any(l=>l.name==layer))throw new Exception("Original serialized sorting field/layer not in audited two-root scope");}'
assert s.count(old)==1
new='if(sorting){var layer=(string)t.GetProperty("SortingLayerName").GetValue(s);if(cfg.sourceInactiveU2D!=null&&cfg.sourceInactiveU2D.Length>0){if(s.gameObject.activeInHierarchy)throw new Exception("Source inactive HUD sorting layer became active");}else if(layer!="BuildingLightCustom"||!SortingLayer.layers.Any(l=>l.name==layer))throw new Exception("Original serialized sorting field/layer not in audited two-root scope");}'
s=s.replace(old,new)
start=s.index('    foreach(var field in node.fields)');end=s.index('\n   }\n  }\n  void CheckEdges()',start);fieldbody=s[start:end];assert fieldbody.endswith('\n    }');helperbody=fieldbody.replace('widget.GetType()','component.GetType()').replace('info.GetValue(widget)','info.GetValue(component)').replace('path+"/"+field.name','PathOf(component.transform)+"/"+field.name')
s=s[:start]+'    ValidateOriginalSourceFields(widget,node);'+s[end:]
anchor='\n  void CheckEdges(){';assert s.count(anchor)==1
new='''
  void ValidateOriginalSourceFields(Component component,U2DSourceNode node){
'''+helperbody+'''
  }
''';s=s.replace(anchor,new+anchor)
anchor='   foreach(var widget in widgets){';assert s.count(anchor)==1
check='''   var sortingExpected=cfg.sourceInactiveSorting??new U2DSourceNode[0];
   var sorting=actor.GetComponentsInChildren<MonoBehaviour>(true).Where(w=>w!=null&&(w.GetType().FullName=="NexgenDragon.RendererSortingLayerModifier"||w.GetType().FullName=="NexgenDragon.RendererSortingOrderModifier")).ToArray();
   if(expected.Length>0){if(sorting.Length!=sortingExpected.Length||NexgenDragon.RendererSortingOrderModifier.StartCalls!=0||NexgenDragon.RendererSortingOrderModifier.UpdateCalls!=0)throw new Exception("Original inactive sorting inventory/lifecycle differs");foreach(var c in sorting){if(c.gameObject.activeInHierarchy)throw new Exception("Original HUD sorting object active");var path=PathOf(c.transform).Replace("(Clone)","");var n=sortingExpected.Single(v=>v.path==path&&v.type==c.GetType().FullName);if(c.enabled!=n.scriptEnabled)throw new Exception("Original sorting enabled differs");ValidateOriginalSourceFields(c,n);}}
''';s=s.replace(anchor,check+anchor)
anchor='void Save(){';assert s.count(anchor)==1
save='''void Save(){ev.originalSortingOrderStartCalls=NexgenDragon.RendererSortingOrderModifier.StartCalls;ev.originalSortingOrderUpdateCalls=NexgenDragon.RendererSortingOrderModifier.UpdateCalls;if(actor!=null){ev.originalInactiveSortingStates=actor.GetComponentsInChildren<MonoBehaviour>(true).Where(c=>c!=null&&(c.GetType().FullName=="NexgenDragon.RendererSortingLayerModifier"||c.GetType().FullName=="NexgenDragon.RendererSortingOrderModifier")).Select(c=>PathOf(c.transform)+" | "+c.GetType().FullName+" | active="+c.gameObject.activeInHierarchy+" | "+(c is NexgenDragon.RendererSortingOrderModifier?"order="+((NexgenDragon.RendererSortingOrderModifier)c).SortingOrder:"layer="+((NexgenDragon.RendererSortingLayerModifier)c).SortingLayerName)).ToArray();}''';s=s.replace(anchor,save);p.write_text(s,encoding='utf-8')
p=P/'outputs/semantic-source.json';semantic=json.loads(p.read_text(encoding='utf-8'));oldsha=sha(p);semantic.update(at=datetime.now().astimezone().isoformat(),variant='R14b_original_inactive_U2D_with_exact_HUD_sorting',parent_R14_snapshot=str(backup),parent_R14_semantic_sha256=oldsha,failed_first_native='20261120-134725-42ce4e',failed_first_root='29200977',failure_reason='Two original SortingOrder components were not implemented; U2D classes loaded with source constructor/cache states and no callbacks. Missing script guard correctly rejected before recording.',original_U2D_field_and_constructor_source_unchanged=True)
proof=E/'原脚本证据/Night与排序_原ARM64.txt';semantic['method_evidence'].append(dict(path=str(proof),sha256=sha(proof)));semantic['source_files']={str(p.relative_to(P)):sha(p) for p in (P/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.asmdef','.xml']};p.write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(project=str(P),backup=str(backup),ready_to_rebuild=True),ensure_ascii=False))
