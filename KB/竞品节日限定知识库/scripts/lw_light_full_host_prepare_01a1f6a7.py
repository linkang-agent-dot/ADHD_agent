"""Cold isolated full-original-component V28 host. Frozen source runtime classes copied byte-for-byte; only capture adapter gets generic camera/storage/evidence fields."""
import hashlib,json,shutil
from pathlib import Path,PureWindowsPath
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');old=E/'UnityProjectCold';new=E/'UnityProjectFullCold_1713';snap=A/'原宿主_v28-before-source-null-diagnostics-0758';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not new.exists() and shutil.disk_usage(E).free>3*2**30
files=read(snap/'manifest.json')['files'];assetfiles=[x for x in files if '\\Assets\\' in x['source']];original_names={PureWindowsPath(x['source']).name for x in assetfiles};new.mkdir();(new/'Assets').mkdir()
for sub in ['Packages','ProjectSettings']:shutil.copytree(old/sub,new/sub)
for p in (old/'Assets').rglob('*'):
 if not p.is_file():continue
 name=p.name[:-5] if p.name.endswith('.meta') else p.name
 if name.endswith('.cs') and name in original_names and name not in ['LwCityPlayer.cs','LwNativePipelineAsset.cs','LwCityBuild.cs']:continue
 dst=new/'Assets'/p.relative_to(old/'Assets');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
proof=[]
for row in assetfiles:
 source=Path(row['archive']);assert source.is_file() and sha(source)==row['sha256'];rel=PureWindowsPath(row['source'].split('\\Assets\\',1)[1]);dest=new/'Assets'/Path(*rel.parts);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest);proof.append({'source':str(source),'dest':str(dest),'sha256':sha(dest),'unchanged':True})
camera='''  void ApplyComparisonCamera(){if(!cfg.fixedComparisonCamera)return;if(cfg.comparisonCameraFOV<=0)throw new Exception("Invalid frozen comparison FOV");camera.transform.position=cfg.comparisonCameraPosition;camera.transform.rotation=Quaternion.Euler(cfg.comparisonCameraEuler);camera.fieldOfView=cfg.comparisonCameraFOV;ev.cameraPosition=camera.transform.position;ev.fixedComparisonCameraUsed=true;ev.perObjectLightFlags="LightProbe|Lightmaps|ReflectionProbes|LightData|OcclusionProbe";}
'''
timeline=(new/'Assets/OriginalPreview/LwTimelinePlayer.cs').read_text(encoding='utf-8-sig');storage=timeline[timeline.index('  string ownStorageRoot;'):timeline.index('  void LoadOriginalBundle')]
for name in ['LwCityPlayer.cs','LwTimelinePlayer.cs']:
 p=new/'Assets/OriginalPreview'/name;s=p.read_text(encoding='utf-8-sig')
 s=s.replace('public class Request {','public class Request { public bool fixedComparisonCamera;public Vector3 comparisonCameraPosition,comparisonCameraEuler;public float comparisonCameraFOV=10;')
 s=s.replace('public class Evidence {','public class Evidence { public bool fixedComparisonCameraUsed;public int nativeVisibleLights;public string perObjectLightFlags;')
 assert '  void FitCamera(){' in s;s=s.replace('  void FitCamera(){',camera+'  void FitCamera(){if(cfg.fixedComparisonCamera){ApplyComparisonCamera();return;}')
 s=s.replace('void Capture(string name){','void Capture(string name){ApplyComparisonCamera();')
 s=s.replace('RenderPipeline.SubmitRenderRequest(camera,new LwFrameRequest{destination=rt});','RenderPipeline.SubmitRenderRequest(camera,new LwFrameRequest{destination=rt});ev.nativeVisibleLights=LwNativePipeline.NativeVisibleLightCount;')
 if name=='LwCityPlayer.cs':
  s=s.replace('Application.persistentDataPath','StorageRoot()');anchor='  void LoadOriginalBundle';assert anchor in s;s=s.replace(anchor,storage+anchor,1)
 p.write_text(s,encoding='utf-8');proof.append({'adapter':str(p),'sha256':sha(p),'changes':['generic fixed accepted camera fields','native visible-light evidence','own Android internal storage path only for City adapter'],'original_source_runtime_classes_changed':False})
# Build script is the proven cold build, with a fresh destination and original mode router.
p=new/'Assets/Editor/LwCityBuild.cs';s=(old/'Assets/Editor/LwCityBuild.cs').read_text(encoding='utf-8-sig');s=s.replace('UnityProjectCold','UnityProjectFullCold_1713').replace('if(new DriveInfo("D").AvailableFreeSpace<5L*1024*1024*1024)throw new Exception("D below5GiB");','if(new DriveInfo("E").AvailableFreeSpace<2L*1024*1024*1024)throw new Exception("E below2GiB build budget");').replace('AddComponent<LwCityPlayer>()','AddComponent<LwModeRouter>()');p.write_text(s,encoding='utf-8')
assert sha(new/'Assets/OriginalPreview/LwNativePipelineAsset.cs')=='44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad'
for row in proof:
 if row.get('unchanged') and ('/OriginalRuntime/' in row['dest'].replace('\\','/') or '/OriginalNova/' in row['dest'].replace('\\','/')):assert sha(Path(row['dest']))==row['sha256']
out=new/'outputs';out.mkdir();(out/'android-prepared.json').write_text('{}',encoding='utf-8')
launcher=(E/'build_lw_light.ps1').read_text(encoding='utf-8-sig');launcher=launcher.replace("$previewProject = 'E:\\CompetitorRender\\LWLight_01a1f6a7_20261120\\UnityProject'","$previewProject = '"+str(new)+"'").replace("(Get-PSDrive -Name D).Free/1GB","(Get-PSDrive -Name E).Free/1GB").replace("$guard['minimumDiskGiB']=5","$guard['minimumDiskGiB']=2").replace('if($guard.freeDiskGiB -lt 5)','if($guard.freeDiskGiB -lt 2)')
launch=E/'build_lw_light_full_1713.ps1';launch.write_text(launcher,encoding='utf-8-sig');assert '-nographics' in launcher and 'WindowStyle Hidden' in launcher
m={'at':datetime.now().astimezone().isoformat(),'project':str(new),'copied_Library':False,'source_snapshot':str(snap),'pipeline_sha256':sha(new/'Assets/OriginalPreview/LwNativePipelineAsset.cs'),'files':proof,'launcher':str(launch),'launch_budget_minutes':30,'source_shader_material_texture_changes':False,'manual_autoplay_added':False,'status':'prepared_only; compilation/native original-state validation pending'};(out/'source_preparation.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'project':str(new),'source_files':len(proof),'launcher':str(launch),'no_Library':not (new/'Library').exists()},ensure_ascii=False))
