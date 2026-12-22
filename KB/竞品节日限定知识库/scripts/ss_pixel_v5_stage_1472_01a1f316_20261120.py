"""Freeze the successful asset-free V5 host and one exact owned original40s root."""
import json,hashlib,shutil,os
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';V=P/'outputs/v5';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(V/'build-result.json')['result']=='Succeeded' and read(V/'build-result.json')['errors']==0 and read(V/'android-process-result.json')['exitCode']==0
assert read(V/'ndk-preferences-before.json')==read(V/'ndk-preferences-after.json')
assert shutil.disk_usage('D:/').free>=5*2**30
old=E/'原生输入/ss_native10_v4_4545_0735';oldid=read(old/'input.json');assert sha(old/'SsOriginalCapture.apk')==oldid['sha256']
for s in oldid['source_snapshot']:assert sha(old/s['copy'])==s['sha256']
src=E/'原生输入/ss_bulk_retry_R002_v4';D=E/'原生输入/ss_pixel1472_v5_1015';assert not D.exists();D.mkdir();(D/'runtime-source').mkdir();(D/'requests').mkdir();(D/'original-bundles').mkdir()
for p in (src/'original-bundles').glob('*.unity3d'):os.link(p,D/'original-bundles'/p.name)
for name in ['device_batch.py','png_probe.py']:shutil.copyfile(src/name,D/name)
shutil.copyfile(V/'SsOriginalCapture_v5.apk',D/'SsOriginalCapture.apk');identity=read(src/'input.json');identity.update(sha256=sha(D/'SsOriginalCapture.apk'),revision=D.name,authority='leader SS assigned own193; neutral preview camera pixel-fit research, no source modification; candidate requires native/visual review, not method approval',source_snapshot=[],host_revision='v5_actual_rendered_pixel_fit',original_source_body_changed=False)
sources=[P/'Assets/Preview/SsNativePlayer.cs',P/'Assets/Preview/SsNativePipelineAsset.cs',P/'Assets/Editor/SsNativeBuild.cs',P/'ProjectSettings/TagManager.asset',P/'Packages/manifest.json',V/'build-result.json',V/'android-process-result.json',V/'android-launch-guard.json',V/'ndk-preferences-before.json',V/'ndk-preferences-after.json']
for p in sources:
 q=D/'runtime-source'/p.name;shutil.copyfile(p,q);identity['source_snapshot'].append({'source':str(p),'copy':q.relative_to(D).as_posix(),'sha256':sha(q)})
for label in ['diagnostic','cycle']:
 cfg=read(src/'requests'/('29201472-'+label+'.json'));cfg['pixelFit']=True;(D/'requests'/('29201472-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'batch.json').write_bytes((src/'batch.json').read_bytes());(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');f=E/'宿主源码/v5_冻结宿主.json';assert not f.exists();f.write_text(json.dumps({'APK_sha256':identity['sha256'],'input':str(D),'input_json_sha256':sha(D/'input.json'),'source_snapshot':identity['source_snapshot'],'build_succeeded':True,'v4_snapshot_unchanged':True,'version':'2022.3.61f1c1','preview_only_change':True},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(D),'APK_sha256':identity['sha256'],'frozen':str(f)},ensure_ascii=False))
