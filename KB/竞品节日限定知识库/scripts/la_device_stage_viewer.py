"""Prepare an immutable AWM input directory; never install or submit a task."""
import argparse,hashlib,json,shutil,zipfile
from pathlib import Path
from la_device_manifest import parse_manifest
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
SOURCES={'la_device_viewer_session.sh':'viewer.sh','la_device_viewer_runner.py':'viewer_runner.py','la_device_manifest.py':'manifest_parser.py'}
PACKAGE='com.tap4fun.competitorpreview'
CONFIG_FIELDS=['bundles','rootBundle','rootAssetPath','rootPathId','resolution','fps','cameraDistance','expectedDuration','captureRequested']
DW_CONFIG_FIELDS=['bundles','rootKey','prefabPath','rootPathId','resolution','fps','captureSeconds','captureRequested','captureMode','sourceColorSpace','observationCameraDirection','observationPadding']
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def copy_sources(out):
    out.mkdir(parents=True,exist_ok=True)
    for source,target in SOURCES.items():shutil.copyfile(Path(__file__).with_name(source),out/target)
def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('--prepare-only',action='store_true');ap.add_argument('--apk',type=Path);ap.add_argument('--mode',choices=['probe','capture'],default='probe');ap.add_argument('--request',type=Path);ap.add_argument('--timeout',type=int,default=300);ap.add_argument('--profile',choices=['la','dw'],default='la');args=ap.parse_args()
    fields=DW_CONFIG_FIELDS if args.profile=='dw' else CONFIG_FIELDS
    config_path='assets/dw-original-preview/config.json' if args.profile=='dw' else 'assets/original-preview/config.json'
    if not 10<=args.timeout<=600:ap.error('--timeout must be 10..600 seconds per run')
    if args.prepare_only:
        out=P/'viewer_prepared_source';copy_sources(out)
        meta={'ready':False,'apk_provided':False,'device_job_submitted':False,'reason':'Scripts prepared only. No APK has been staged, installed or run.','package':PACKAGE}
        (out/'preparation.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps({'source':str(out),**meta}));return
    if not args.apk or not args.apk.is_file():ap.error('Provide an existing completed viewer APK; no placeholder APK is accepted')
    identity=parse_manifest(args.apk)
    if identity['package']!=PACKAGE:ap.error('Refusing package '+identity['package']+'; only the isolated competitorpreview package is allowed')
    if 'armeabi-v7a' not in identity['native_abis']:ap.error('The APK must contain standalone armeabi-v7a native libraries')
    if identity['manifest'].get('requiredSplitTypes'):ap.error('A base split without its ABI is not a standalone viewer APK')
    with zipfile.ZipFile(args.apk) as archive:
        if config_path not in archive.namelist():ap.error('Original full preview config is missing from the APK')
        apk_config=archive.read(config_path)
    original_config=json.loads(apk_config)
    if any(k not in original_config for k in fields):ap.error('APK preview config is incomplete')
    request_hash='no_request'
    if args.mode=='capture':
        if not args.request or not args.request.is_file():ap.error('capture requires a reviewed --request JSON file')
        request=json.loads(args.request.read_text(encoding='utf-8'))
        if any(k not in request for k in fields) or not request.get('bundles'):ap.error('request.json must be the complete reviewed config, not partial overrides')
        if request.get('captureRequested') is not True:ap.error('The reviewed request must explicitly set captureRequested=true')
        request_hash=digest(args.request)[:12]
    elif args.request:ap.error('probe mode does not write a capture request')
    sha=digest(args.apk);source_hash=hashlib.sha256(b''.join(Path(__file__).with_name(n).read_bytes() for n in SOURCES)).hexdigest()[:12]
    out=P/'viewer_sources'/(sha[:16]+'_'+args.mode+'_'+request_hash+'_'+source_hash);copy_sources(out)
    target=out/'viewer.apk'
    if not target.exists():shutil.copyfile(args.apk,target)
    if digest(target)!=sha:raise RuntimeError('Staged viewer APK hash mismatch')
    identity.update(apk_sha256=sha,source_apk=str(args.apk.resolve()));(out/'expected_identity.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'apk_original_config.json').write_bytes(apk_config)
    if args.request:shutil.copyfile(args.request,out/'request.json')
    command=['awm','run','--json','--no-git','--dir',str(out),'--workspace','gamelab-competitorpreview-oneplus-20261117','--device','serial:5a6cd7d3','--device-keep-apps','--detach','--timeout','20m','--output','out/**','--','sh','viewer.sh','--apk','viewer.apk','--identity','expected_identity.json','--mode',args.mode,'--timeout',str(args.timeout)]
    if args.mode=='capture':command.extend(['--request','request.json'])
    if args.profile=='dw':command.extend(['--profile','dw'])
    meta={'ready_for_review':True,'device_job_submitted':False,'installed':False,'mode':args.mode,'profile':args.profile,'package':identity['package'],'versionName':identity['versionName'],'versionCode':identity['versionCode'],'native_abis':identity['native_abis'],'apk_sha256':sha,'argv':command,'required_pre_submit_check':'Recheck serial 5a6cd7d3 is ready and has no other job; never use takeover. device-keep-apps is intentional: runner uninstalls only its new viewer after successful collection and retains data on failure.'}
    (out/'submission_prepared_only.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'source':str(out),**meta},ensure_ascii=False))
if __name__=='__main__':main()
