"""Own isolated LW host: existing original Timeline runtime plus exact V28 light pipeline and fixed comparison camera."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');P=Path('D:/CompetitorRender/LWCityHalf_01a1f316_20261119');Q=E/'UnityProject';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert P.is_dir();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage(E).free>=8*2**30
if Q.exists():
    assert sha(Q/'Assets/OriginalPreview/LwCityPlayer.cs')==sha(P/'Assets/OriginalPreview/LwCityPlayer.cs'),'Only resume unchanged partial own clone'
    assert sha(Q/'Assets/Editor/LwCityBuild.cs')==sha(P/'Assets/Editor/LwCityBuild.cs')
else:
    for name in ['Assets','Packages','ProjectSettings','Library','.android','.gradle']:
        assert (P/name).is_dir();shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir(exist_ok=True)
frozen=A/'原宿主_v28-before-source-null-diagnostics-0758';m=json.loads((frozen/'manifest.json').read_text(encoding='utf-8-sig'));pipeline=frozen/'LwNativePipelineAsset.cs';proof=next(r for r in m['files'] if Path(r['archive']).name==pipeline.name);assert sha(pipeline)==proof['sha256']
shutil.copyfile(pipeline,Q/'Assets/OriginalPreview/LwNativePipelineAsset.cs')
p=Q/'Assets/OriginalPreview/LwCityPlayer.cs';code=p.read_text(encoding='utf-8-sig');original=code
old='public bool capture,fitParticleBounds,fitVisiblePixels;';assert code.count(old)==1;code=code.replace(old,old+' public bool fixedComparisonCamera;public Vector3 comparisonCameraPosition,comparisonCameraEuler;public float comparisonCameraFOV=10;')
old='public bool sourceCountsMatch, diagnosticOnly=true;';assert code.count(old)==1;code=code.replace(old,old+'public bool fixedComparisonCameraUsed;public int nativeVisibleLights;public string perObjectLightFlags;')
old='  void FitCamera(){\n';assert code.count(old)==1;code=code.replace(old,old+'   if(cfg.fixedComparisonCamera){ApplyComparisonCamera();return;}\n')
anchor='  void FitCamera(){';method='''  void ApplyComparisonCamera(){if(!cfg.fixedComparisonCamera)return;if(cfg.comparisonCameraFOV<=0)throw new Exception("Invalid frozen comparison FOV");camera.transform.position=cfg.comparisonCameraPosition;camera.transform.rotation=Quaternion.Euler(cfg.comparisonCameraEuler);camera.fieldOfView=cfg.comparisonCameraFOV;ev.cameraPosition=camera.transform.position;ev.fixedComparisonCameraUsed=true;ev.perObjectLightFlags="LightProbe|Lightmaps|ReflectionProbes|LightData|OcclusionProbe";}
''';code=code.replace(anchor,method+anchor)
anchor='  void Capture(string name){';assert code.count(anchor)==1;code=code.replace(anchor,anchor+'ApplyComparisonCamera();')
# Capture executes the original rendering path; record actual visible light count after drawing.
old='RenderPipeline.SubmitRenderRequest(camera,new LwFrameRequest{destination=rt});';assert code.count(old)>=2
code=code.replace(old,old+'ev.nativeVisibleLights=LwNativePipeline.NativeVisibleLightCount;')
p.write_text(code,encoding='utf-8')
build=Q/'Assets/Editor/LwCityBuild.cs';s=build.read_text(encoding='utf-8-sig');old='D:\\CompetitorRender\\LWCityHalf_01a1f316_20261119';assert old in s;s=s.replace(old,str(Q).replace('/','\\'));s=s.replace('com.tap4fun.lwcityhalf01a1f316','com.tap4fun.lwlight01a1f6a7').replace('PlayerSettings.bundleVersion="0.1.0"','PlayerSettings.bundleVersion="0.28.1"');build.write_text(s,encoding='utf-8')
launcher=(R/'scripts/lw_city_half_01a1f316/run_local.ps1').read_text(encoding='utf-8-sig');assert old in launcher;launcher=launcher.replace(old,str(Q).replace('/','\\')).replace("$resolved.StartsWith('D:\\CompetitorRender\\'","$resolved.StartsWith('E:\\CompetitorRender\\LWLight_01a1f6a7_20261120\\'")
launcher=launcher.replace('$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait','$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru\n    $process.WaitForExit()\n    $process.Refresh()')
(E/'build_lw_light.ps1').write_text(launcher,encoding='utf-8-sig')
prepared=json.loads((P/'outputs/android-prepared.json').read_text(encoding='utf-8-sig'));prepared.update(project=str(Q),package='com.tap4fun.lwlight01a1f6a7',revision='V28-light-fixed-camera-01a1f6a7');(Q/'outputs/android-prepared.json').write_text(json.dumps(prepared,ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(),'project':str(Q),'parent_project_read_only':str(P),'V28_frozen_source':str(frozen/'manifest.json'),'V28_pipeline_sha256':sha(pipeline),'private_pipeline_sha256':sha(Q/'Assets/OriginalPreview/LwNativePipelineAsset.cs'),'original_player_before_sha256':hashlib.sha256(original.encode()).hexdigest(),'changes':['Exact approved V28 native directional white light + LightData/OcclusionProbe pipeline copied byte-identically.','General fixed comparison camera takes old approved position/Euler/FOV from request; original period, resources and playback remain unchanged.','Record native visible light count and fixed-camera proof.','Own package identity only; source Shader/material/texture assets unchanged.'],'source_files':{str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.dll','.asmdef')}}
(E/'host_preparation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(Q),'pipeline':result['V28_pipeline_sha256'],'launcher':str(E/'build_lw_light.ps1')},ensure_ascii=False))
