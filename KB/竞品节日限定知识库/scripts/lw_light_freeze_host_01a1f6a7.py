"""Freeze successful private host and final device/source evidence before color review."""
import hashlib,json,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');P=E/'UnityProjectCold';Q=E/'冻结宿主_成功版';assert not Q.exists();Q.mkdir();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert read(P/'outputs/build-result.json')=={'result':'Succeeded','errors':0};assert read(P/'outputs/android-process-result.json')['exitCode']==0
files=[]
for p in (P/'Assets').rglob('*'):
    if p.is_file() and p.suffix in ('.cs','.dll','.asmdef','.xml','.meta'):
        dest=Q/'Assets'/p.relative_to(P/'Assets');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest);files.append({'path':str(dest),'relative':str(p.relative_to(P)),'sha256':sha(dest)})
for name in ['LwCityOriginal.apk','build-result.json','android-process-result.json','android-original-build.log','android-launch-guard.json','ndk-preferences-before.json','ndk-preferences-after.json']:
    p=P/'outputs'/name;assert p.is_file();shutil.copyfile(p,Q/name)
pipeline=P/'Assets/OriginalPreview/LwNativePipelineAsset.cs';assert sha(pipeline)=='44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad';assert sha(P/'outputs/LwCityOriginal.apk')=='97ef21d289cdeabc39241d9a0ae892f0cfb5f3bebadb4ec8c1f85102ce4c7b3e'
lease=read(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json'));active=[k for k,v in lease['devices'].items() if v.get('state')!='released' and '01a1f6a7' in str(v.get('current_owner'))];assert not active
jobs=read(E/'jobs.json')['jobs'];assert all(j['released'] and j['native_captured'] and j['matches'] for j in jobs.values())
proof={'at':datetime.now().astimezone().isoformat(),'APK':str(Q/'LwCityOriginal.apk'),'APK_sha256':sha(Q/'LwCityOriginal.apk'),'V28_pipeline_exact_SHA256':sha(pipeline),'successful_build':True,'source_files':files,'comparison_camera_general_request_extension':True,'original_shader_material_texture_mutations':False,'active_own_device_leases':active,'sample_jobs':{sid:{k:j[k] for k in ('job','serial','matches','released','result','receipt')} for sid,j in jobs.items()},'known_failed_devices':{'MI9_859cab5e':'ADB INSTALL_FAILED_USER_RESTRICTED; never installed; no security settings changed','DXQBB21C01200250':'Normal own-tool installer confirmation timed out; own pending dialog cancelled, home UI observed, no tool installed; registration released'},'failed_builds_retained':['failed_build_01','failed_build_02','UnityProject'],'bulk_started':False,'new_A_B_C':[0,0,0]}
(Q/'manifest.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'frozen':str(Q/'manifest.json'),'APK_sha256':proof['APK_sha256'],'active_own_leases':active},ensure_ascii=False))
