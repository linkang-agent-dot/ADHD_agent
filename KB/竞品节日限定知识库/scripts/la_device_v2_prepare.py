import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
from la_device_manifest import parse_manifest
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
apk=Path(r'D:\CompetitorRender\LA_20261117\outputs\CompetitorOriginalPreview.apk')
identity=parse_manifest(apk)
assert identity['package']=='com.tap4fun.competitorpreview' and identity['versionName']=='0.2.0' and int(identity['versionCode'])==2,identity
assert apk.stat().st_size==70033829
with zipfile.ZipFile(apk) as z:config=json.loads(z.read('assets/original-preview/config.json'))
assert len(config['bundles'])==22 and abs(config['expectedDuration']-10.666666666666666)<0.00001
config.update(captureRequested=True,captureMode='cycle',fps=12,resolution=2048,cameraDistance=50)
out=root/'viewer_requests/v2_black_crow_world_dist50_cycle.json'
out.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'identity':identity,'request':str(out)},ensure_ascii=False))
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('la_device_stage_viewer.py')),'--apk',str(apk),'--mode','capture','--request',str(out),'--timeout','600'],check=True)
