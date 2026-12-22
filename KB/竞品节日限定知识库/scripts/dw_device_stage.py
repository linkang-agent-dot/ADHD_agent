"""Stage a completed, explicitly authorized DW viewer APK; no device operation."""
import argparse,hashlib,json,subprocess,sys,zipfile
from pathlib import Path
from la_device_manifest import parse_manifest
ap=argparse.ArgumentParser();ap.add_argument('--apk',type=Path,required=True);ap.add_argument('--sha256',required=True);ap.add_argument('--root',choices=['40001','40002'],required=True);args=ap.parse_args()
identity=parse_manifest(args.apk)
assert identity['package']=='com.tap4fun.competitorpreview' and identity['versionName']=='0.6.0' and int(identity['versionCode'])==6,identity
assert hashlib.sha256(args.apk.read_bytes()).hexdigest()==args.sha256
request=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\DarkWar_原资源播放链\播放器')/(args.root+'_原walk与特效.json')
config=json.loads(request.read_text(encoding='utf-8-sig'))
assert str(config['rootKey'])==args.root and isinstance(config['rootPathId'],str) and len(config['bundles'])==18
assert config['sourceColorSpace']=='Linear' and config['captureMode']=='cycle' and config['captureRequested'] is True and config['fps']==30 and config['resolution']==2048 and config['captureSeconds']==2.4
with zipfile.ZipFile(args.apk) as z:embedded=json.loads(z.read('assets/dw-original-preview/config.json'))
assert embedded['bundles']==config['bundles']
print(json.dumps({'root':args.root,'apk_sha256':args.sha256,'version':'0.6.0/code6','request':str(request),'camera_role':'Resource observation angle, not game camera','capture_role':'2.4-second original walk and FX interval, not game presentation cycle'},ensure_ascii=False))
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('la_device_stage_viewer.py')),'--apk',str(args.apk),'--mode','capture','--request',str(request),'--timeout','600','--profile','dw'],check=True)
