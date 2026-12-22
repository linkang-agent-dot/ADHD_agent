"""Isolated original shader day-state calibration and immutable-evidence camera comparison."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');P=E/'UnityProjectSortingR4';Q=E/'UnityProjectDayR5';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
if not Q.exists():
 for name in ['Assets','Packages','ProjectSettings','Library']:shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
 for name in ['caches','wrapper']:
  if (P/'.gradle'/name).is_dir():shutil.copytree(P/'.gradle'/name,Q/'.gradle'/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
else:
 assert not (Q/'outputs/SsOriginalCapture.apk').exists() and not (Q/'outputs/android-prepared.json').exists()
 for rel in ['Assets/Preview/SsNativePlayer.cs','Assets/Editor/SsNativeBuild.cs']:assert sha(Q/rel)==sha(P/rel),'Only untouched partial clone may resume'
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
p=Q/'Assets/Preview/SsNativePlayer.cs';code=p.read_text(encoding='utf-8')
def change(old,new):
 global code
 assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
change('public bool capture,pixelFit;','public bool capture,pixelFit,neutralDayPreview,fixedCameraFromEvidence;public int originalPrerollFrames;public Vector3 fixedCameraPosition;public float fixedOrthoSize;public string fixedCameraSourceJob,fixedCameraSourceProbeSha256,evidencePurpose;')
change('public string framingMethod=','public int shaderIsDayTime,originalPrerollFrames;public float shaderNightBeginTime;public string environmentScope,fixedCameraSourceJob,fixedCameraSourceProbeSha256;public string framingMethod=')
anchor='    output=Path.Combine(output,cfg.runId);'
insert='''    if(cfg.originalPrerollFrames<0||cfg.originalPrerollFrames>7200||cfg.fixedCameraFromEvidence&&(cfg.fixedOrthoSize<=0||float.IsNaN(cfg.fixedOrthoSize)||float.IsInfinity(cfg.fixedOrthoSize)||float.IsNaN(cfg.fixedCameraPosition.sqrMagnitude)||float.IsInfinity(cfg.fixedCameraPosition.sqrMagnitude)))throw new Exception("Invalid source comparison request");
    // Original DayAndNightModule direct=true writes beginTime0; disabled day/night returns IsDayTime=true.
    Shader.SetGlobalFloat("_NightBeginTime",0f);Shader.SetGlobalInt("_IsDayTime",cfg.neutralDayPreview?1:0);
    ev.shaderIsDayTime=Shader.GetGlobalInt("_IsDayTime");ev.shaderNightBeginTime=Shader.GetGlobalFloat("_NightBeginTime");ev.environmentScope=cfg.neutralDayPreview?"Original shader direct daytime neutral preview, not full world weather":"Legacy zero-global night-state control, calibration only";ev.originalPrerollFrames=cfg.originalPrerollFrames;
'''
change(anchor,insert+anchor);change('   if(cfg.pixelFit){','   if(cfg.pixelFit&&!cfg.fixedCameraFromEvidence){')
anchor='   ok=false;try{CreateActor();ev.phase="capturing_original_motion";Save();ok=true;}catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;'
insert='''   if(cfg.fixedCameraFromEvidence){cam.transform.position=cfg.fixedCameraPosition;cam.orthographicSize=cfg.fixedOrthoSize;ev.cameraPosition=cam.transform.position;ev.orthoSize=cam.orthographicSize;ev.fixedCameraSourceJob=cfg.fixedCameraSourceJob;ev.fixedCameraSourceProbeSha256=cfg.fixedCameraSourceProbeSha256;ev.framingMethod="Exact immutable prior camera, original direction; pixel edges checked per captured frame";}
''';change(anchor,insert+anchor)
anchor='   string frameDir=Path.Combine(output,"frames");'
insert='''   for(int preroll=0;preroll<cfg.originalPrerollFrames;preroll++){
    yield return new WaitForEndOfFrame();ok=false;try{CheckMaterials();ok=true;}catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;
   }
''';change(anchor,insert+anchor)
change('  void CheckMaterials(){foreach','  void CheckMaterials(){if(Shader.GetGlobalInt("_IsDayTime")!=(cfg.neutralDayPreview?1:0)||Shader.GetGlobalFloat("_NightBeginTime")!=0f)throw new Exception("Original shader environment input drift");foreach')
p.write_text(code,encoding='utf-8');p=Q/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(P))==1;p.write_text(s.replace(str(P),str(Q)),encoding='utf-8');s=(E/'build_ss_sorting_r4.ps1').read_text(encoding='utf-8-sig');assert str(P) in s and '$process.WaitForExit()' in s;(E/'build_ss_day_r5.ps1').write_text(s.replace(str(P),str(Q)),encoding='utf-8-sig')
proofs=[E/'原脚本证据/昼夜全局_原ARM64.txt',E/'原脚本证据/昼夜全局_原调用链.json',E/'原Shader诊断/TimeCycleSprite/all_segments.json',E/'原Shader诊断/TimeCycleSprite/platform9_segment0_glsl0.glsl',E/'原Sprite颜色诊断/29201564/原Sprite与颜色_证据.json'];semantic=read(P/'outputs/semantic-source.json');semantic.update(at=datetime.now().astimezone().isoformat(),changes_from_R4=['Only original shader environment globals: direct beginTime0, day flag1 or legacy0 control. Source original shader/material/texture/Sprite/PS/Animator unchanged.','Optional fixed camera from archived actual native probe, and natural preroll frames at original12fps without forcePlay/speed/seed changes. Calibration captures are not full-cycle deliverables.','DayAndNightModule.IsDayTime returns1 when feature disabled; direct=true uses SetGlobalFloat0 and SetGlobalInt(IsDayTime). GLES original shader confirms weight=1-clamp((Time.y-begin)*.8333333) for day1. Shader string names are directly from compiled GLSL. Full game weather equivalence not claimed.'],day_source_proofs={str(p):sha(p) for p in proofs},source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')});(Q/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8');(Q/'outputs/android-prepared.json').write_text(json.dumps({'runtime_version':'ss_day_r5','project':str(Q),'asset_free':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'launcher':str(E/'build_ss_day_r5.ps1'),'source_resources_changed':False},ensure_ascii=False))
