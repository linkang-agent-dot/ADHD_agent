"""Stage one approved v3 skin, without any AWM submission or device operation."""
import argparse,hashlib,json,subprocess,sys,zipfile
from pathlib import Path
from la_device_manifest import parse_manifest
ap=argparse.ArgumentParser();ap.add_argument('--apk',type=Path,required=True);ap.add_argument('--sha256',required=True);ap.add_argument('--skin',choices=['1005','1013','1017'],required=True);args=ap.parse_args()
actual=parse_manifest(args.apk)
approved={'bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb':('0.3.0',3),'4dd7073fc0f4d6f56a8c0ca1b3b26ef26c25dfa03d2c4ca35bec34a7cceb1fe2':('0.5.0',5)}
assert args.sha256 in approved and actual['package']=='com.tap4fun.competitorpreview' and (actual['versionName'],int(actual['versionCode']))==approved[args.sha256],actual
assert hashlib.sha256(args.apk.read_bytes()).hexdigest()==args.sha256
configs=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\Android原资源播放器\v3')
request=next(configs.glob(args.skin+'_*.json'));config=json.loads(request.read_text(encoding='utf-8-sig'))
assert config['captureMode']=='cycle' and config['captureRequested'] is True and config['fps']==12 and config['resolution']==2048 and config['cameraDistance']==100
assert len(config['bundles'])==22 and isinstance(config['rootPathId'],str) and config['prefabPath']==config['rootAssetPath']
with zipfile.ZipFile(args.apk) as z:original=json.loads(z.read('assets/original-preview/config.json'))
assert original['bundles']==config['bundles']
print(json.dumps({'skin':args.skin,'apk_sha256':args.sha256,'expected_root':config['expectedRoot'],'request':str(request)},ensure_ascii=False))
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('la_device_stage_viewer.py')),'--apk',str(args.apk),'--mode','capture','--request',str(request),'--timeout','600'],check=True)
