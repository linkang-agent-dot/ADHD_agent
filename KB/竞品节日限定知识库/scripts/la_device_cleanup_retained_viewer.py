"""Recover and uninstall only our exact failed v3 viewer, under an exclusive lease."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);ap.add_argument('--sha256',default='bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb');args=ap.parse_args()
assert args.sha256 in ['bba89824a5942775fe8aa7b0e5e20fe1850da1525433525e76508a28d5f2e2eb','621a731e9699e17cc6d0909d8a3004fd1b718c5871cf821a918bf84ab61b67f9']
assert os.environ.get('ANDROID_SERIAL')=='5a6cd7d3'
pkg='com.tap4fun.competitorpreview';remote='/sdcard/Android/data/'+pkg+'/files'
adb=os.environ.get('AWM_ADB','adb');out=Path('out')/os.environ['AWM_JOB_ID'];out.mkdir(parents=True,exist_ok=True)
def call(*argv,timeout=60):return subprocess.check_output([adb,*argv],timeout=timeout)
probe=json.loads(call('exec-out','cat',remote+'/probe.json'))
assert probe['run_id']==args.run_id and probe['phase']=='failed',probe
path=call('shell','pm','path',pkg).decode().strip().removeprefix('package:')
assert path.startswith('/data/app/') and path.endswith('/base.apk')
sha=hashlib.sha256(call('exec-out','cat',path,timeout=90)).hexdigest()
assert sha==args.sha256
before=call('shell','pm','list','packages','-3','-f').decode()
call('shell','am','force-stop',pkg)
pull=call('pull',remote,str(out/'recovered_files'),timeout=120).decode();(out/'pull.txt').write_text(pull,encoding='utf-8')
assert (out/'recovered_files'/'probe.json').is_file() and (out/'recovered_files'/'runs'/args.run_id).is_dir()
(out/'uninstall.txt').write_bytes(call('uninstall',pkg))
after=call('shell','pm','list','packages','-3','-f').decode()
clean=lambda text:sorted(line for line in text.splitlines() if not line.endswith('='+pkg))
assert clean(before)==clean(after)
(out/'cleanup.json').write_text(json.dumps({'run_id':args.run_id,'verified_apk_sha256':sha,'recovered':True,'only_new_viewer_uninstalled':True,'other_packages_unchanged':True},indent=2),encoding='utf-8')
