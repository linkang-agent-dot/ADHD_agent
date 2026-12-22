"""Reuse immutable verified APKs and safe probe, with a unique output tag and no download."""
import json,shutil,uuid
from pathlib import Path
from datetime import datetime
SRC=Path(r'D:\gamelab_cache\_awm\20261117\lastz_smoke\input')
BASE=Path(r'D:\gamelab_cache\_awm\20261119\lastz_dynamic')
assert shutil.disk_usage('D:\\').free>5*2**30
tag='lastz_'+uuid.uuid4().hex[:12];out=BASE/tag;assert not out.exists()
runner=(SRC/'run.sh').read_text(encoding='utf-8');probe=(SRC/'guest_probe.py').read_text(encoding='utf-8')
assert 'PKG=com.readygo.barrel.gp' in runner and 'preexisting_target=true; not overwritten or opened' in runner
assert 'third-party/native account UI' in probe and "pkg='com.readygo.barrel.gp'" in probe
assert probe.count('time.sleep(585)')==1 and probe.count("out=Path('out')")==1
assert runner.count('mkdir -p out')==1 and runner.count('versionCode=|versionName=')==1
runner=runner.replace('mkdir -p out','mkdir -p out/'+tag).replace('out/','out/'+tag+'/')
# The first replacement already added a tag to mkdir; keep one unique directory.
runner=runner.replace('mkdir -p out/'+tag+'/'+tag,'mkdir -p out/'+tag)
runner=runner.replace('versionCode=|versionName=','versionCode=|versionName=|firstInstallTime=|lastUpdateTime=')
runner=runner.replace('installed=1\n',"installed=1\ndate -u +%Y-%m-%dT%H:%M:%SZ > out/"+tag+"/install_finished_utc.txt\nadb_one shell date +%z > out/"+tag+"/device_zone.txt\n")
probe=probe.replace("out=Path('out')","out=Path('out/"+tag+"')").replace('time.sleep(585)','time.sleep(885)').replace('after_cancel_600s','after_cancel_900s')
compile(probe,'guest_probe.py','exec')
out.mkdir(parents=True)
apks=sorted(SRC.glob('*.apk'));assert len(apks)==3
checks=(SRC/'apk-inputs.sha256').read_bytes();assert b'\r' not in checks
for p in apks:(out/p.name).hardlink_to(p)
(out/'apk-inputs.sha256').write_bytes(checks)
(out/'run.sh').write_bytes(runner.encode('utf-8'));(out/'guest_probe.py').write_bytes(probe.encode('utf-8'))
data={'at':datetime.now().astimezone().isoformat(),'input':str(out),'output_tag':tag,'workspace':'gamelab-lastz-dynamic-20261119','package':'com.readygo.barrel.gp','serial':'R5CR30YEZ2F','source':str(SRC),'apk_bytes':sum(p.stat().st_size for p in apks),'new_apk_download_bytes':0,'hardlinks':True,'observation_seconds':900,'retention':'Use device-keep-apps only for this verified new install; save original absence, Success and package timestamps before any later continuation or cleanup.'}
receipt=BASE/(tag+'_preparation.json');receipt.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
