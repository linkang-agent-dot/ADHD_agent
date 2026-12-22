"""Stage a bounded phone observation from verified original inputs; no APK downloads or resigning."""
import argparse,json,uuid,shutil,re
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--game',choices=['lastz','darkwar'],required=True);ap.add_argument('--serial',required=True);ap.add_argument('--seconds',type=int,default=600);a=ap.parse_args()
assert 180<=a.seconds<=900 and shutil.disk_usage('D:\\').free>5*2**30
pkg,oldseconds={'lastz':('com.readygo.barrel.gp',600),'darkwar':('com.readygo.dark.gp',180)}[a.game]
src=Path(r'D:\gamelab_cache\_awm\20261117')/(a.game+'_smoke')/'input'
base=Path(r'D:\gamelab_cache\_awm\20261119')/(a.game+'_dynamic');tag=a.game+'_'+uuid.uuid4().hex[:12];out=base/tag
runner=(src/'run.sh').read_text(encoding='utf-8');probe=(src/'guest_probe.py').read_text(encoding='utf-8')
assert 'PKG='+pkg in runner and 'preexisting_target=true; not overwritten or opened' in runner and 'third-party/native account UI' in probe
assert runner.count('mkdir -p out')==1 and probe.count("out=Path('out')")==1 and probe.count(f'time.sleep({oldseconds-15})')==1
runner=runner.replace('out/','out/'+tag+'/').replace('mkdir -p out','mkdir -p out/'+tag)
runner=runner.replace('or app retention.','retention only when explicitly requested for this new owned install.')
assert runner.count('versionCode=|versionName=')==1
runner=runner.replace('versionCode=|versionName=','versionCode=|versionName=|firstInstallTime=|lastUpdateTime=')
runner=runner.replace('installed=1\n',f'installed=1\ndate -u +%Y-%m-%dT%H:%M:%SZ > out/{tag}/install_finished_utc.txt\nadb_one shell date +%z > out/{tag}/device_zone.txt\n')
# A known bad phone clock should fail before installing; never change the clock.
guard=f'''adb_one shell date -u +%Y > out/{tag}/device_year.txt
test "$(tr -d '\\r\\n' < out/{tag}/device_year.txt)" = "{datetime.now().year}" || exit 44
adb_one shell df -k /data > out/{tag}/data_space.txt
'''
runner=runner.replace('adb_one install-multiple *.apk',guard+'adb_one install-multiple *.apk')
probe=probe.replace("out=Path('out')",f"out=Path('out/{tag}')").replace(f'time.sleep({oldseconds-15})',f'time.sleep({a.seconds-15})').replace(f'after_cancel_{oldseconds}s',f'after_cancel_{a.seconds}s')
compile(probe,'guest_probe.py','exec');assert not out.exists();out.mkdir(parents=True)
checks=(src/'apk-inputs.sha256').read_bytes();assert b'\r' not in checks
apks=sorted(src.glob('*.apk'));assert len(apks)==3
for p in apks:(out/p.name).hardlink_to(p)
(out/'apk-inputs.sha256').write_bytes(checks);(out/'run.sh').write_bytes(runner.encode('utf-8'));(out/'guest_probe.py').write_bytes(probe.encode('utf-8'))
data={'at':datetime.now().astimezone().isoformat(),'game':a.game,'package':pkg,'serial':a.serial,'input':str(out),'output_tag':tag,'workspace':'gamelab-'+a.game+'-dynamic-20261119','source':str(src),'observation_seconds':a.seconds,'apk_bytes':sum(p.stat().st_size for p in apks),'new_apk_download_bytes':0,'hardlinks':True,'no_clock_network_or_account_changes':True}
(base/(tag+'_preparation.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(data,ensure_ascii=False))
