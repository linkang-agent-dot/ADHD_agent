"""Separate R14 host: exact original inactive U2D constructors/fields; active callbacks reject."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');src=D/'UnityProjectLightR12';out=D/'UnityProjectU2DInactiveR14';assert not out.exists() and shutil.disk_usage('D:/').free>=7*2**30
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
out.mkdir()
for sub in ['Assets','Packages','ProjectSettings']:shutil.copytree(src/sub,out/sub)
(out/'outputs').mkdir();(out/'outputs/android-prepared.json').write_text(json.dumps(dict(runtime_version='v14',scope='Original inactive U2D field/constructor branch only; active branch unsupported')),encoding='utf-8')
shutil.copyfile(S/'ss_back_u2d_inactive_original_01a1f32a.cs',out/'Assets/Plugins/U2DInactiveOriginal.cs')
p=out/'Packages/manifest.json';m=rd(p);m['dependencies'].update({'com.unity.modules.ui':'1.0.0','com.unity.modules.textrendering':'1.0.0'});p.write_text(json.dumps(m,indent=2),encoding='utf-8')
p=out/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8')
anchor=' [Serializable] public class SourceBundle';assert s.count(anchor)==1
classes=''' [Serializable] public class U2DSourceField {public string name,kind,stringValue;public int intValue;public float floatValue;public bool boolValue,objectNonNull;public Vector4 vectorValue;}
 [Serializable] public class U2DSourceNode {public string path,type;public bool scriptEnabled;public U2DSourceField[] fields;}
''';s=s.replace(anchor,classes+anchor)
changes={
 'public string[] expectedOriginalNullMeshSlots;':'public string[] expectedOriginalNullMeshSlots;public U2DSourceNode[] sourceInactiveU2D;',
 'public string lightScope=':'public string u2dScope="Original serialized fields and constructors retained; source inactive ancestry and field values checked each frame; any unsupported active callback rejects capture; original namebar not displayed";public int u2dWidgetConstruct,u2dSpriteConstruct,u2dTextConstruct,u2dRejectedCallbacks,u2dCount;public string[] originalU2DStates;public string lightScope=',
 'if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData)':'bool u2d=t.Assembly.GetName().Name=="Assembly-CSharp-firstpass"&&(t.FullName=="U2DSpriteMesh"||t.FullName=="U2DTextMesh");if(u2d)((U2DWidgetMesh)s).ValidateAuditedInactive();if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData&&!u2d)',
 'void CheckMaterials(){':'void CheckMaterials(){ValidateOriginalInactiveU2D();',
 'void Save(){':'void Save(){ev.u2dWidgetConstruct=U2DInactiveEvidence.WidgetConstruct;ev.u2dSpriteConstruct=U2DInactiveEvidence.SpriteConstruct;ev.u2dTextConstruct=U2DInactiveEvidence.TextConstruct;ev.u2dRejectedCallbacks=U2DInactiveEvidence.RejectedCallbacks;if(actor!=null){var widgets=actor.GetComponentsInChildren<U2DWidgetMesh>(true);ev.u2dCount=widgets.Length;ev.originalU2DStates=widgets.Select(w=>PathOf(w.transform)+" | "+w.OriginalCacheState()).ToArray();}'
}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
anchor='  void CheckEdges(){';assert s.count(anchor)==1
gate='''  void ValidateOriginalInactiveU2D(){
   if(actor==null)return;
   if(U2DInactiveEvidence.RejectedCallbacks!=0)throw new Exception("Original U2D active callback observed: "+U2DInactiveEvidence.LastRejected);
   if(actor.GetComponentsInChildren<U2DAlphaGroup>(true).Length!=0)throw new Exception("U2DAlphaGroup attachment outside audited source scope");
   var widgets=actor.GetComponentsInChildren<U2DWidgetMesh>(true);var expected=cfg.sourceInactiveU2D??new U2DSourceNode[0];
   if(widgets.Length!=expected.Length)throw new Exception("Original inactive U2D count differs");
   foreach(var widget in widgets){widget.ValidateAuditedInactive();var path=PathOf(widget.transform).Replace("(Clone)","");var node=expected.Single(n=>n.path==path&&n.type==widget.GetType().FullName);if(widget.enabled!=node.scriptEnabled)throw new Exception("Original U2D enabled field differs: "+path);
    foreach(var field in node.fields){System.Reflection.FieldInfo info=null;for(var t=widget.GetType();t!=null&&info==null;t=t.BaseType)info=t.GetField(field.name,System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.Public|System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.DeclaredOnly);if(info==null)throw new Exception("Original U2D field absent: "+field.name);var value=info.GetValue(widget);bool same=false;
     switch(field.kind){
      case "float":same=Mathf.Abs(Convert.ToSingle(value)-field.floatValue)<.0001f;break;
      case "int":same=Convert.ToInt32(value)==field.intValue;break;
      case "bool":same=Convert.ToBoolean(value)==field.boolValue;break;
      case "string":same=(value as string)==field.stringValue;break;
      case "object":same=((value as UnityEngine.Object)!=null)==field.objectNonNull;break;
      case "color":same=((Vector4)(Color)value-field.vectorValue).sqrMagnitude<.00000001f;break;
      case "vector2":var v=(Vector2)value;same=(new Vector4(v.x,v.y,0,0)-field.vectorValue).sqrMagnitude<.00000001f;break;
     }
     if(!same)throw new Exception("Original U2D serialized field mismatch: "+path+"/"+field.name);
    }
   }
  }
''';s=s.replace(anchor,gate+anchor);p.write_text(s,encoding='utf-8')
p=out/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(src))==1;p.write_text(s.replace(str(src),str(out)),encoding='utf-8');assert sha(out/'Assets/Preview/SsNativePipelineAsset.cs')==sha(src/'Assets/Preview/SsNativePipelineAsset.cs')
evidence=[D/'U2D14/原构造与常量证据.json',E/'原脚本证据/U2D_原ARM64.txt',E/'U2D10/原U2D字段与网格.json',E/'U2D10/原U2D有效激活与回调范围.json',E/'U2D10/U2D原禁用父节点_精确动画激活审计.json',E/'U2D10/精确引用片段事件与绑定审计.json']
semantic=dict(at=datetime.now().astimezone().isoformat(),variant='R14_original_inactive_U2D_constructor_and_fields',ids=['29200810','29200811','29200977','29200978','29200979','29201062','29201126','29201127','29201134','29201160'],parent_project=str(src),parent_APK_sha256=sha(src/'outputs/SsOriginalCapture.apk'),method_evidence=[dict(path=str(p),sha256=sha(p)) for p in evidence],scope='Original constructors and all serialized U2D fields preserved. Only the original inactive p_building_name branch is supported: exact original field/ancestry checks each frame, no animation activation path in original clips, any active callback hard rejects. No source component removed/disabled, no namebar rendering or full original UI lifecycle equivalence asserted.',baseline_pipeline_sha256=sha(out/'Assets/Preview/SsNativePipelineAsset.cs'),source_files={str(p.relative_to(out)):sha(p) for p in (out/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.asmdef','.xml']},qualified_count=0)
(out/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');s=(D/'build_ss_light_r12.ps1').read_text(encoding='utf-8-sig');assert s.count(str(src))==1;launcher=D/'build_ss_u2d_r14.ps1';launcher.write_text(s.replace(str(src),str(out)),encoding='utf-8-sig');print(json.dumps(dict(project=str(out),launcher=str(launcher),prepared_only=True),ensure_ascii=False))
