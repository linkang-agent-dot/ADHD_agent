"""Freeze compiled restricted host evidence for peer read-only handover, not approval."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');P=E/'UnityProjectVisibilityR1';F=E/'冻结宿主_VisibilityR1';R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not F.exists();semantic=read(P/'outputs/semantic-source.json');build=read(P/'outputs/build-result.json');process=read(P/'outputs/android-process-result.json');assert build['result']=='Succeeded' and build['errors']==0 and process['exitCode']==0
F.mkdir();files=[]
def copy(src,relative):
    dest=F/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);assert sha(src)==sha(dest);files.append({'path':str(dest),'relative':relative,'sha256':sha(dest),'bytes':dest.stat().st_size})
for name,h in semantic['source_files'].items():assert sha(P/name)==h;copy(P/name,'runtime-source/'+str(Path(name).relative_to('Assets')))
for name in ['semantic-source.json','build-result.json','android-process-result.json','android-launch-guard.json','ndk-preferences-before.json','ndk-preferences-after.json','android-original-build.log','android-prepared.json']:copy(P/'outputs'/name,'build/'+name)
for p in (P/'ProjectSettings').glob('*'):
    if p.is_file():copy(p,'ProjectSettings/'+p.name)
copy(P/'outputs/SsOriginalCapture.apk','SsOriginalCapture.apk');copy(E/'build_ss_visibility_r1.ps1','build_ss_visibility_r1.ps1')
m={'at':datetime.now().astimezone().isoformat(),'variant':'VisibilityR1_restricted_original_prefab_preview','files':files,'APK_sha256':sha(F/'SsOriginalCapture.apk'),'APK_package':'com.tap4fun.ssvisibility01a1f6a7','supported_scope':semantic['supported'],'hardcoded_own20_guard':True,'peers_must_reaudit_own_ID_fields_and_rebuild_unique_package':True,'full_Night_runtime_restored':False,'host_variant_leader_approved':False,'ready':False}
(F/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'宿主冻结回执.json').write_text(json.dumps({'manifest':str(F/'manifest.json'),'manifest_sha256':sha(F/'manifest.json'),'APK_sha256':m['APK_sha256'],'ready':False,'full_Night_runtime_restored':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'manifest':str(F/'manifest.json'),'APK_sha256':m['APK_sha256'],'ready':False},ensure_ascii=False))
