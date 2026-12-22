"""Normalize absent optional request data in the capture adapter. Archive R1 source and keep its APK/receipts intact; original game component classes are untouched."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');project=E/'UnityProjectFullCold_1713';archive=E/'冻结源_FullR1_330b8643';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not archive.exists();archive.mkdir()
for sub in ['Assets','Packages','ProjectSettings']:shutil.copytree(project/sub,archive/sub)
proof=[{'project':str(p),'frozen':str(archive/p.relative_to(project)),'sha256':sha(p)} for p in (project/'Assets').rglob('*') if p.is_file()]
assert all(sha(Path(r['frozen']))==r['sha256'] for r in proof)
(archive/'manifest.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'R1_APK_SHA256':'330b8643e958fabd1648465a580db140b21d2c3adaf94f61d8afdf74626e7d6a','files':proof},ensure_ascii=False,indent=2),encoding='utf-8')
p=project/'Assets/OriginalPreview/LwTimelinePlayer.cs';s=p.read_text(encoding='utf-8-sig');anchor='cfg=JsonUtility.FromJson<Request>(text);';assert s.count(anchor)==1
pattern='"originalManagedTimelineSpec"\\s*:\\s*\\{';guard='if(!System.Text.RegularExpressions.Regex.IsMatch(text,'+json.dumps(pattern)+'))cfg.originalManagedTimelineSpec=null;'
s=s.replace(anchor,anchor+guard);p.write_text(s,encoding='utf-8')
p=project/'Assets/Editor/LwCityBuild.cs';s=p.read_text(encoding='utf-8-sig');oldapk='Path.Combine(project,"outputs/LwCityOriginal.apk")';oldresult='Path.Combine(project,"outputs/build-result.json")';assert s.count(oldapk)==s.count(oldresult)==1
s=s.replace(oldapk,'Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APK")').replace(oldresult,'Path.Combine(Path.GetDirectoryName(Environment.GetEnvironmentVariable("ORIGINAL_PREVIEW_APK")),"build-result.json")');p.write_text(s,encoding='utf-8')
out=project/'outputs_r2';out.mkdir();(out/'android-prepared.json').write_text('{}',encoding='utf-8');launch=(E/'build_lw_light_full_1713.ps1').read_text(encoding='utf-8-sig');anchor="$previewOut = Join-Path $previewProject 'outputs'";assert launch.count(anchor)==1;launch=launch.replace(anchor,"$previewOut = Join-Path $previewProject 'outputs_r2'");target=E/'build_lw_light_full_r2_1740.ps1';target.write_text(launch,encoding='utf-8-sig')
assert sha(project/'outputs/LwCityOriginal.apk')=='330b8643e958fabd1648465a580db140b21d2c3adaf94f61d8afdf74626e7d6a'
for row in proof:
 path=Path(row['project'])
 if '/OriginalRuntime/' in path.as_posix() or '/OriginalNova/' in path.as_posix():assert sha(path)==row['sha256']
m={'at':datetime.now().astimezone().isoformat(),'reason':'R1 diagnostic failed before rendering: JsonUtility supplied a default nested ManagedTimelineSpec for an absent/null source field. Treat it as absent only when raw source JSON has no object value; declared source objects still use all original validation.','source_request_modified':False,'original_component_classes_changed':False,'autoplay_added':False,'pipeline_sha256':sha(project/'Assets/OriginalPreview/LwNativePipelineAsset.cs'),'R1_frozen_source':str(archive/'manifest.json'),'R1_APK_unchanged':True,'new_launcher':str(target),'status':'adapter prepared; R2 compile/native checks pending'};(out/'source_preparation.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(m,ensure_ascii=False))
