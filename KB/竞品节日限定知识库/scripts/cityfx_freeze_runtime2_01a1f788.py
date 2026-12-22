"""Archive the exact successful R2 build without rebuilding or editing the Unity project."""
import hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788';E=Path('E:/CompetitorRender/DCityFX_01a1f788_20261120');Q=E/'UnityProjectR1';F=Path('D:/CompetitorRender/DCityFX_01a1f788_20261120/frozen_runtime_R2')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=read(A/'host_preparation_R2.json');assert not F.exists()
assert all(sha(Q/p)==s for p,s in proof['source_files'].items())
assert sha(Q/'outputs/R2/LwCityOriginal.apk')=='05a452fbdedc34d75dbb55827c64f91d48069527a640cf556ef9f39c08602c1d'
F.mkdir(parents=True)
for p in proof['source_files']:
    dst=F/p;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(Q/p,dst)
for p in (Q/'outputs/R2').iterdir():
    if p.is_file():shutil.copyfile(p,F/p.name)
manifest=dict(native_runtime_revision='R2',source_files=proof['source_files'],APK_sha256=sha(F/'LwCityOriginal.apk'),source_build_result=read(F/'build-result.json'),source_process_result=read(F/'android-process-result.json'),never_rebuild_this_APK_path=True)
(F/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(A/'runtime_R2_frozen.json').write_text(json.dumps(dict(path=str(F/'manifest.json'),sha256=sha(F/'manifest.json')),indent=2),encoding='utf-8')
print(json.dumps(dict(path=str(F),build=manifest['source_build_result'],process=manifest['source_process_result']),ensure_ascii=False))
