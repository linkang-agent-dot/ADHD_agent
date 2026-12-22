"""Prepare an owned LW D-FX preview host with the unchanged V28 lighting pipeline."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120')
Q=E/'UnityProjectR1'
P=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/UnityProjectCold')
F=P.parent/'冻结宿主_成功版'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not Q.exists(),'Do not overwrite a prepared or built host'
assert shutil.disk_usage(E).free>=5*2**30 and shutil.disk_usage('D:/').free>=5*2**30
assert sha(F/'Assets/OriginalPreview/LwNativePipelineAsset.cs')=='44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad'
shutil.copytree(F/'Assets',Q/'Assets')
for name in ['Packages','ProjectSettings','.android','.gradle']:
    assert (P/name).is_dir()
    shutil.copytree(P/name,Q/name,ignore=shutil.ignore_patterns('*.lock','*.tmp'))
for name in ['outputs','Temp']:(Q/name).mkdir()
player=Q/'Assets/OriginalPreview/LwCityPlayer.cs';code=player.read_text(encoding='utf-8-sig')
def replace(old,new):
    global code
    assert code.count(old)==1,old[:100]
    code=code.replace(old,new)
replace('public string rootBundle, rootPath, skinId,runId;', 'public string rootBundle, rootPath, skinId,runId,hostRootBundle,hostRootPath,hostVisualChildPath;')
replace('Camera camera; GameObject actor; string output;', 'Camera camera; GameObject actor,host; string output;')
replace('public bool sourceCountsMatch, diagnosticOnly=true;', 'public bool sourceCountsMatch, diagnosticOnly=true;public string hostSourceRoot,hostSourceVisualPath;public int hostRenderers,hostParticles,hostAnimators,hostMissingScripts;')
replace('    if(cfg.lods!=null)ReplaySourceLOD0();', '''    if(cfg.lods!=null)ReplaySourceLOD0();
    if(!string.IsNullOrEmpty(cfg.hostRootBundle)){
     var originalHost=byName[cfg.hostRootBundle].LoadAsset<GameObject>(cfg.hostRootPath);if(originalHost==null)throw new Exception("Exact original host missing");
     var visual=string.IsNullOrEmpty(cfg.hostVisualChildPath)?originalHost.transform:originalHost.transform.Find(cfg.hostVisualChildPath);if(visual==null)throw new Exception("Exact original host visual child missing");
     host=Instantiate(visual.gameObject);host.name=visual.name;ev.hostSourceRoot=cfg.hostRootPath;ev.hostSourceVisualPath=cfg.hostVisualChildPath;
     ev.hostRenderers=host.GetComponentsInChildren<Renderer>(true).Length;ev.hostParticles=host.GetComponentsInChildren<ParticleSystem>(true).Length;ev.hostAnimators=host.GetComponentsInChildren<Animator>(true).Length;
     foreach(var t in host.GetComponentsInChildren<Transform>(true))ev.hostMissingScripts+=t.GetComponents<MonoBehaviour>().Count(x=>x==null);
     if(ev.hostMissingScripts!=0||host.GetComponentsInChildren<MonoBehaviour>(true).Length!=0)throw new Exception("Host visual subtree requires original runtime restoration");
    }''')
replace('var visible=actor.GetComponentsInChildren<Renderer>(true).Where', 'var visible=PreviewRenderers().Where')
replace('  void FitCamera(){', '  Renderer[] PreviewRenderers(){return actor.GetComponentsInChildren<Renderer>(true).Concat(host!=null?host.GetComponentsInChildren<Renderer>(true):new Renderer[0]).ToArray();}\n  void FitCamera(){')
# Keep source effect component/timing gates scoped to the effect. Only visual framing/material validation includes the host.
anchor='  void CheckSourceMaterials(){'
assert code.count(anchor)==1
code=code.replace(anchor,anchor+'''if(host!=null)foreach(var r in host.GetComponentsInChildren<Renderer>(true)){if(!r.enabled||!r.gameObject.activeInHierarchy)continue;foreach(var m in r.sharedMaterials)CheckRequiredMaterial(r,m);}''')
player.write_text(code,encoding='utf-8',newline='\n')
build=Q/'Assets/Editor/LwCityBuild.cs';s=build.read_text(encoding='utf-8-sig')
assert str(P).replace('/','\\') in s
s=s.replace(str(P).replace('/','\\'),str(Q).replace('/','\\')).replace('com.tap4fun.lwlight01a1f6a7','com.tap4fun.dcityfx01a1f788').replace('0.28.1','0.28.2')
build.write_text(s,encoding='utf-8',newline='\n')
launcher=(R/'scripts/lw_city_half_01a1f316/run_local.ps1').read_text(encoding='utf-8-sig')
launcher=launcher.replace('D:\\CompetitorRender\\LWCityHalf_01a1f316_20261119',str(Q).replace('/','\\')).replace("$resolved.StartsWith('D:\\CompetitorRender\\'","$resolved.StartsWith('E:\\CompetitorRender\\DCityFX_01a1f788_20261120\\'")
launcher=launcher.replace('$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru -Wait','$process = Start-Process -FilePath $unityExe -ArgumentList $arguments -WindowStyle Hidden -PassThru\n    $process.WaitForExit()\n    $process.Refresh()')
(E/'build_R1.ps1').write_text(launcher,encoding='utf-8-sig')
shutil.copyfile(P/'outputs/android-prepared.json',Q/'outputs/android-prepared.json')
result=dict(at=datetime.now().astimezone().isoformat(),project=str(Q),parent_frozen_source=str(F/'manifest.json'),pipeline_sha256=sha(Q/'Assets/OriginalPreview/LwNativePipelineAsset.cs'),changes=['General optional original default-host visual subtree in a separate instance.','Source effect playback, component checks and period remain scoped to the original effect.','Framing and required-material validation include original host and effect.','Reject host visual subtrees with unresolved original scripts.','Own package identity.'],original_assets_modified=False,source_files={str(p.relative_to(Q)):sha(p) for p in (Q/'Assets').rglob('*') if p.is_file() and p.suffix in ['.cs','.dll','.asmdef']})
(A/'host_preparation_R1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(project=str(Q),launcher=str(E/'build_R1.ps1'),pipeline=result['pipeline_sha256']),ensure_ascii=False))
