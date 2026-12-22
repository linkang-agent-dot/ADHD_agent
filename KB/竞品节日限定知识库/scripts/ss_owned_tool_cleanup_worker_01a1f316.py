"""After a lost own job, remove only its byte-identical tool on a newly leased idle phone."""
import hashlib,json,os,signal,subprocess,time
from pathlib import Path
e=json.loads(Path('expected.json').read_text(encoding='utf-8-sig'))
assert e['package']=='com.tap4fun.ssoriginal' and e['prior_job'] and e['prior_workspace']
adb=os.environ.get('AWM_ADB');serial=os.environ.get('ANDROID_SERIAL');out=Path('out');out.mkdir(exist_ok=True)
r={'serial':serial,'process_only':bool(e.get('process_only')),'prior_job':e['prior_job'],'prior_workspace':e['prior_workspace'],'package':e['package'],'expected_apk_sha256':e['sha256'],'game_client_installed':False,'phone_mutations':[],'verified_absent':False}
def cmd(*args):return subprocess.run([adb,'-s',serial,*args],capture_output=True,timeout=90,check=True).stdout
def package_path(label):
 p=subprocess.run([adb,'-s',serial,'shell','pm','path',e['package']],capture_output=True,timeout=90)
 r[label+'_returncode']=p.returncode;assert p.returncode in (0,1)
 raw=p.stdout.decode('utf-8','replace').strip();listed=cmd('shell','pm','list','packages',e['package']).decode('utf-8','replace').splitlines()
 present='package:'+e['package'] in listed;assert bool(raw)==present,'pm path/list disagree'
 return raw
try:
 # Only an explicitly requested, source/SHA-bound orphan from our exact workspace may stop.
 processes=subprocess.check_output(['ps','-axo','pid=,command='],encoding='utf-8')
 for line in processes.splitlines():
  if 'device_batch.py' not in line:continue
  pid=line.split(None,1)[0]
  cwd=subprocess.run(['lsof','-a','-p',pid,'-d','cwd','-Fn'],capture_output=True,encoding='utf-8',timeout=15)
  assert cwd.returncode in (0,1)
  if any(x=='n'+e['prior_workspace'] for x in cwd.stdout.splitlines()):
   assert e.get('stop_owned_orphan'),'Prior producer still alive: no phone mutation'
   prior=Path(e['prior_workspace']);assert hashlib.sha256((prior/'device_batch.py').read_bytes()).hexdigest()==e['prior_worker_sha256'];assert hashlib.sha256((prior/'SsOriginalCapture.apk').read_bytes()).hexdigest()==e['sha256'];assert json.loads((prior/'input.json').read_text(encoding='utf-8-sig'))['sha256']==e['sha256']
   pid=int(pid);assert pid!=os.getpid();os.kill(pid,signal.SIGTERM);r.setdefault('terminated_owned_pids',[]).append({'pid':pid,'command':line,'workspace':str(prior),'worker_sha256':e['prior_worker_sha256'],'APK_sha256':e['sha256']})
   for attempt in range(20):
    check=subprocess.run(['ps','-p',str(pid),'-o','stat='],capture_output=True,encoding='utf-8',timeout=10)
    if not check.stdout.strip() or check.stdout.strip().startswith('Z'):break
    time.sleep(.25)
   else:raise AssertionError('Owned orphan did not exit: no phone mutation')
 r['owned_orphan_process_check_complete']=True
 if e.get('process_only'):raise SystemExit(0)
 assert adb and serial,'Phone cleanup requires a fresh device lease'
 raw=package_path('pm_before');r['pm_before']=raw
 if raw:
  paths=[x.removeprefix('package:') for x in raw.splitlines() if x.startswith('package:')]
  assert len(paths)==1 and paths[0].endswith('/base.apk'),'Unexpected split/package layout; no uninstall'
  r['actual_apk_sha256']=hashlib.sha256(cmd('exec-out','cat',paths[0])).hexdigest()
  assert r['actual_apk_sha256']==e['sha256'],'Installed APK differs from own lost input; no uninstall'
  cmd('shell','am','force-stop',e['package']);r['phone_mutations'].append('force-stop exact own package')
  r['uninstall']=cmd('uninstall',e['package']).decode('utf-8','replace').strip();assert r['uninstall']=='Success';r['phone_mutations'].append('uninstall SHA-matched own tool')
 else:r['uninstall']='already absent; no uninstall executed'
 r['pm_after']=package_path('pm_after');r['verified_absent']=not r['pm_after'];assert r['verified_absent']
finally:
 (out/'owned_cleanup_receipt.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(r,ensure_ascii=False),flush=True)
