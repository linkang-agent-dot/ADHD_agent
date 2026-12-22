"""Independent R13 hypothesis: original per-object flags, neutral main light; camera defaults unchanged."""
import shutil,json,hashlib
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');src=D/'UnityProjectLightR12';out=D/'UnityProjectNeutralR13';assert not out.exists() and shutil.disk_usage('D:/').free>=7*2**30
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
out.mkdir()
for sub in ['Assets','Packages','ProjectSettings']:shutil.copytree(src/sub,out/sub)
(out/'outputs').mkdir();(out/'outputs/android-prepared.json').write_text(json.dumps(dict(runtime_version='v13',scope='Neutral preview lighting hypothesis, no original world environment claim')),encoding='utf-8')
pipeline=D/'管线候选_R13/SsNativePipelineAsset.cs';p=out/'Assets/Preview/SsNativePipelineAsset.cs';assert sha(p)==rd(D/'管线候选_R13/候选说明.json')['baseline_sha256'];shutil.copyfile(pipeline,p)
s=p.read_text(encoding='utf-8');old='static Light neutralPreviewMainLight;';assert s.count(old)==1;s=s.replace(old,old+'public static int LastVisibleLights;public const int OriginalPerObjectFlags=0x51b;')
old='var cull=context.Cull(ref parameters);context.SetupCameraProperties(c);';assert s.count(old)==1;s=s.replace(old,'var cull=context.Cull(ref parameters);LastVisibleLights=cull.visibleLights.Length;context.SetupCameraProperties(c);');p.write_text(s,encoding='utf-8')
p=out/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8')
changes={
 'public bool capture,pixelFit;':'public bool capture,pixelFit,fixedCameraFromEvidence;public int originalPrerollFrames;public Vector3 fixedCameraPosition;public float fixedOrthoSize;public string fixedCameraSourceJob,fixedCameraSourceProbeSha256;',
 'public int pixelFitFrames,pixelUnionX0,pixelUnionY0,pixelUnionX1,pixelUnionY1;':'public int pixelFitFrames,pixelUnionX0,pixelUnionY0,pixelUnionX1,pixelUnionY1;public int originalPrerollFrames,pipelineVisibleLights,pipelinePerObjectFlags;public string fixedCameraSourceJob,fixedCameraSourceProbeSha256;',
 'if(cfg.pixelFit){\n    ok=false;try{CreateActor();':'if(cfg.pixelFit&&!cfg.fixedCameraFromEvidence){\n    ok=false;try{CreateActor();',
 '   ok=false;try{CreateActor();ev.phase="capturing_original_motion";':'   if(cfg.fixedCameraFromEvidence){cam.transform.position=cfg.fixedCameraPosition;cam.orthographicSize=cfg.fixedOrthoSize;ev.cameraPosition=cam.transform.position;ev.orthoSize=cam.orthographicSize;ev.fixedCameraSourceJob=cfg.fixedCameraSourceJob;ev.fixedCameraSourceProbeSha256=cfg.fixedCameraSourceProbeSha256;ev.framingMethod="Derived fixed camera from immutable original PNG window; original direction; every frame pixel edges checked";}\n   ok=false;try{CreateActor();ev.phase="capturing_original_motion";',
 '   string frameDir=Path.Combine(output,"frames");':'   for(int preroll=0;preroll<cfg.originalPrerollFrames;preroll++){yield return new WaitForEndOfFrame();ok=false;try{CheckMaterials();ev.originalPrerollFrames++;ok=true;}catch(Exception ex){Fail(ex.ToString());}if(!ok)yield break;}\n   string frameDir=Path.Combine(output,"frames");',
 'void Save(){':'void Save(){ev.pipelineVisibleLights=SsNativePipeline.LastVisibleLights;ev.pipelinePerObjectFlags=SsNativePipeline.OriginalPerObjectFlags;'
}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
anchor='    cfg=JsonUtility.FromJson<Request>(File.ReadAllText(Path.Combine(dataRoot,"request.json")));';assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n    if(cfg.originalPrerollFrames<0||cfg.originalPrerollFrames>7200||cfg.fixedCameraFromEvidence&&(cfg.fixedOrthoSize<=0||float.IsNaN(cfg.fixedOrthoSize)||float.IsInfinity(cfg.fixedOrthoSize)||float.IsNaN(cfg.fixedCameraPosition.sqrMagnitude)||float.IsInfinity(cfg.fixedCameraPosition.sqrMagnitude)))throw new Exception("Invalid bounded source-camera/preroll request");')
p.write_text(s,encoding='utf-8');p=out/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count(str(src))==1;p.write_text(s.replace(str(src),str(out)),encoding='utf-8')
old=rd(src/'outputs/semantic-source.json');methods=old['method_evidence'];e=D/'原脚本证据/逐对象灯光标志_原ARM64.txt';methods=methods+[dict(path=str(e),sha256=sha(e))]
r5=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原生输入/ss_back_r5_daycal_legacy/runtime-source/Preview/SsNativePlayer.cs')
semantic=dict(at=datetime.now().astimezone().isoformat(),variant='R13_neutral_main_light_original_per_object_flags',parent_project=str(src),parent_APK_sha256=sha(src/'outputs/SsOriginalCapture.apk'),method_evidence=methods,original_per_object_flags='0x51b',original_resources_changed=False,original_materials_or_shaders_changed=False,scope='Generic neutral white directional preview light plus original SS per-object flags. Additional source light nodes remain inactive only. Fixed-camera/natural-preroll optional host controls copied from prior R5 pattern, default false/0 leaves prior camera behavior. Original world environment is not asserted. This host is unapproved until native visual comparison/regression.',camera_reference=str(r5),camera_reference_sha256=sha(r5),source_files={str(p.relative_to(out)):sha(p) for p in (out/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.asmdef','.xml']})
(out/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8')
s=(D/'build_ss_light_r12.ps1').read_text(encoding='utf-8-sig');assert s.count(str(src))==1;launcher=D/'build_ss_neutral_r13.ps1';launcher.write_text(s.replace(str(src),str(out)),encoding='utf-8-sig');print(json.dumps(dict(project=str(out),launcher=str(launcher),source_assets_unchanged=True,compiled=False),ensure_ascii=False))
