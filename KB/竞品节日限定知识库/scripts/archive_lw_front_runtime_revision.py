"""Freeze the owned source/build provenance before changing the next native host revision."""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--name');ap.add_argument('--repair-apk-locations',action='store_true');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119');STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
def preserve_apk(digest):
    canonical=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入/_immutable_objects')/digest
    if canonical.is_file():assert hashlib.sha256(canonical.read_bytes()).hexdigest()==digest;return canonical
    raw=(PROJECT/'outputs/LwCityOriginal.apk').read_bytes();assert hashlib.sha256(raw).hexdigest()==digest
    target=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原宿主APK')/(digest+'.apk');target.parent.mkdir(exist_ok=True)
    if target.exists():assert target.read_bytes()==raw
    else:target.write_bytes(raw)
    assert hashlib.sha256(target.read_bytes()).hexdigest()==digest;return target
if args.repair_apk_locations:
    for p in STAGE.glob('原宿主_*/manifest.json'):
        value=json.loads(p.read_text(encoding='utf-8-sig'))
        if 'apk_sha256' not in value:continue
        target=preserve_apk(value['apk_sha256'])
        if value.get('apk_preserved_in_immutable_input')==str(target):continue
        backup=p.with_name('manifest_APK路径校正前.json');assert not backup.exists();shutil.copyfile(p,backup)
        value['apk_preserved_in_immutable_input']=str(target);value['apk_location_byte_verified']=True;p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'repaired':str(p),'apk':str(target)},ensure_ascii=False))
    raise SystemExit
assert args.name and args.name.replace('-','').isalnum()
out=STAGE/('原宿主_'+args.name);assert not out.exists();out.mkdir()
sources=[*PROJECT.glob('Assets/OriginalPreview/*.cs'),*PROJECT.glob('Assets/OriginalRuntime/*.cs'),*PROJECT.glob('Assets/Editor/*.cs'),PROJECT/'Assets/Plugins/Unity.Timeline.dll',PROJECT/'outputs/android-process-result.json',PROJECT/'outputs/build-result.json',ROOT/'scripts/lw_timeline_front_01a1f32a/source_origins.json']
rows=[]
sources.extend(PROJECT.glob('Assets/OriginalNova/*.cs'));sources.extend(PROJECT.glob('Assets/OriginalNova/*.asmdef'))
for source in sources:
    target=out/source.name;assert not target.exists();shutil.copyfile(source,target)
    digest=hashlib.sha256(target.read_bytes()).hexdigest();assert digest==hashlib.sha256(source.read_bytes()).hexdigest()
    rows.append({'source':str(source),'archive':str(target),'sha256':digest})
digest=hashlib.sha256((PROJECT/'outputs/LwCityOriginal.apk').read_bytes()).hexdigest();apk=preserve_apk(digest)
value={'at':datetime.now().astimezone().isoformat(),'files':rows,'apk_sha256':digest,'apk_preserved_in_immutable_input':str(apk),'apk_location_byte_verified':True,'scope':'Original project-owned sources and successful build result before the next change. Not new capture validation.'}
(out/'manifest.json').write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'archive':str(out),'files':len(rows),'apk_sha256':value['apk_sha256']},ensure_ascii=False))
