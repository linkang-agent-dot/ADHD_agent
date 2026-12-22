"""Stage a new SS camera-preview revision from immutable v3 requests without altering originals."""
import argparse,json,hashlib,shutil,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--diagnostic-only',action='store_true');args=ap.parse_args()
assert args.revision.replace('_','').isalnum()
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';base=E/'原生输入/ss_native10_v3_0710';dest=E/'原生输入'/args.revision;assert not dest.exists();dest.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(P/'outputs/build-result.json')['result']=='Succeeded'
batch=read(base/'batch.json');runs=[r for r in batch['runs'] if r['id'] in args.ids];assert {r['id'] for r in runs}==set(args.ids)
for sub in ('requests','original-bundles','runtime-source'):(dest/sub).mkdir()
files=set()
for run in runs:
 for label in ('diagnostic','cycle'):
  name=run['id']+'-'+label+'.json';cfg=read(base/'requests'/name);cfg['cameraEuler']={'x':45,'y':45,'z':0};(dest/'requests'/name).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8');files.update(b['file'] for b in cfg['bundles'])
for filename in files:shutil.copyfile(base/'original-bundles'/filename,dest/'original-bundles'/filename)
shutil.copyfile(P/'outputs/SsOriginalCapture.apk',dest/'SsOriginalCapture.apk');shutil.copyfile(R/'ss_city_device_worker_01a1f316_20261120.py',dest/'device_batch.py');shutil.copyfile(base/'png_probe.py',dest/'png_probe.py')
sources=[P/'Assets/Preview/SsNativePlayer.cs',P/'Assets/Preview/SsNativePipelineAsset.cs',P/'Assets/Editor/SsNativeBuild.cs',P/'ProjectSettings/TagManager.asset',P/'Packages/manifest.json',P/'outputs/build-result.json',P/'outputs/android-process-result.json'];snap=[]
for p in sources:target=dest/'runtime-source'/p.name;shutil.copyfile(p,target);snap.append({'source':str(p),'copy':target.relative_to(dest).as_posix(),'sha256':sha(target)})
contract=read(base/'input.json');contract.update(sha256=sha(dest/'SsOriginalCapture.apk'),source_snapshot=snap,revision=args.revision,camera_preview='Euler45/45/0 aligned to original Sprite plane quaternion; original client camera not asserted',historical_v3_input=str(base),historical_v3_qualified=False)
(dest/'input.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding='utf-8');(dest/'batch.json').write_text(json.dumps({'runs':runs,'diagnostic_only':args.diagnostic_only},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'input':str(dest),'ids':args.ids,'diagnostic_only':args.diagnostic_only,'bundles':len(files),'APK_sha256':contract['sha256']},ensure_ascii=False))
