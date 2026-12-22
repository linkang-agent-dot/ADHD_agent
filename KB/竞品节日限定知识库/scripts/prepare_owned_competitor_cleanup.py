"""Stage exact-identity cleanup from successful observation artifacts, without APK sync."""
import argparse,json,re,shutil,subprocess
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser(__doc__)
for key in ['job','serial','package']:ap.add_argument('--'+key,required=True)
ap.add_argument('--artifacts',type=Path,required=True);ap.add_argument('--dest',type=Path,required=True)
a=ap.parse_args(); src=a.artifacts
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
job=json.loads(subprocess.check_output([awm,'status',a.job,'--json'],encoding='utf-8'))
assert job['state']=='passed' and job['exitCode']==0 and job['device']['serial']==a.serial
assert (src/'preflight.txt').read_text().strip()=='preexisting_target=false'
assert (src/'install.txt').read_text().strip()=='Success'
raw=(src/'package_version.txt').read_text();zone=(src/'device_zone.txt').read_text().strip()
proof={'original_job':a.job,'serial':a.serial,'package':a.package,'original_absent':True,'install_success':True,'zone':zone,'source_artifacts':str(src)}
for key,pattern in {'versionCode':r'\bversionCode=(\d+)','versionName':r'\bversionName=(\S+)','firstInstallTime':r'firstInstallTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)','lastUpdateTime':r'lastUpdateTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)'}.items():
    m=re.search(pattern,raw);assert m,key
    proof[key]=int(m[1]) if key=='versionCode' else m[1]
start=datetime.fromisoformat(job['started'].replace('Z','+00:00'));end=datetime.fromisoformat((src/'install_finished_utc.txt').read_text().strip().replace('Z','+00:00'))
for key in ['firstInstallTime','lastUpdateTime']:
    assert start<=datetime.strptime(proof[key]+zone,'%Y-%m-%d %H:%M:%S%z')<=end
assert not a.dest.exists();a.dest.mkdir(parents=True)
(a.dest/'origin-proof.json').write_bytes((json.dumps(proof,indent=2)+'\n').encode('utf-8'))
shutil.copyfile(Path(__file__).with_name('awm_cleanup_owned_competitor_worker.py'),a.dest/'cleanup.py')
(a.dest/'original-job.json').write_text(json.dumps(job,indent=2),encoding='utf-8')
print(json.dumps({'input':str(a.dest),'proof':proof},ensure_ascii=False))
