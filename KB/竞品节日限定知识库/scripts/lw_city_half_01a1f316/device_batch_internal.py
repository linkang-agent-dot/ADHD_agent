"""Own debug-tool internal files only; compatible with scoped-storage OEMs."""
import hashlib,json,os,subprocess,time,tarfile,io,shutil
from pathlib import Path,PurePosixPath
from png_probe import inspect
PKG='com.tap4fun.lwcityhalf01a1f316';ROOT='files'
adb=os.environ['AWM_ADB'];serial=os.environ['ANDROID_SERIAL'];out=Path('out');out.mkdir(exist_ok=True)
receipt={'serial':serial,'job':os.environ.get('AWM_JOB_ID'),'package':PKG,'storage':'own Android getFilesDir; no external-storage permission changes','game_client_installed':False,'accepted_media':False,'runs':[]};installed=False
def call(*args,check=True,input=None):
 r=subprocess.run([adb,'-s',serial,*args],input=input,capture_output=True,timeout=240)
 if check and r.returncode:raise RuntimeError(str(args[:4])+': '+r.stderr.decode('utf-8','replace')[:350])
 return r
def text(*args,check=True):return call(*args,check=check).stdout.decode('utf-8','replace').strip()
def read(name):
 r=call('exec-out','run-as',PKG,'cat',ROOT+'/output/'+name,check=False)
 try:return json.loads(r.stdout) if r.returncode==0 else None
 except ValueError:return None
def wait_done(runid):
 start=time.monotonic()
 while time.monotonic()-start<300:
  d=read(runid+'/done.json')
  if d and d.get('done'):return d
  time.sleep(1)
 raise RuntimeError('No fresh completion for '+runid)
def pull_run(runid,dest):
 data=call('exec-out','run-as',PKG,'tar','-C',ROOT+'/output/'+runid,'-cf','-','.').stdout;dest.mkdir(parents=True,exist_ok=True);base=dest.resolve()
 with tarfile.open(fileobj=io.BytesIO(data),mode='r:*') as archive:
  for member in archive:
   relative=PurePosixPath(member.name);assert not relative.is_absolute() and '..' not in relative.parts and not member.issym() and not member.islnk()
   target=dest/Path(*relative.parts);assert target.resolve().is_relative_to(base)
   if member.isdir():target.mkdir(parents=True,exist_ok=True)
   elif member.isfile():
    target.parent.mkdir(parents=True,exist_ok=True)
    with archive.extractfile(member) as source,target.open('wb') as handle:shutil.copyfileobj(source,handle)
try:
 identity=json.loads(Path('input.json').read_text(encoding='utf-8'));apk=Path('LwCityOriginal.apk');assert hashlib.sha256(apk.read_bytes()).hexdigest()==identity['sha256']
 receipt['preexisting_target']=text('shell','pm','path',PKG,check=False).startswith('package:');assert not receipt['preexisting_target'],'Refuse preexisting viewer'
 assert 'armeabi-v7a' in text('shell','getprop','ro.product.cpu.abilist').split(',')
 text('shell','input','keyevent','KEYCODE_WAKEUP');receipt['install']=text('install',str(apk));installed=True
 component=text('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER',PKG).splitlines()[-1];assert component.startswith(PKG+'/')
 text('shell','run-as',PKG,'mkdir','-p',ROOT+'/original-bundles');uid=int(text('shell','run-as',PKG,'id','-u'));gid=int(text('shell','run-as',PKG,'id','-g'))
 packed=io.BytesIO()
 def owner(m):m.uid=uid;m.gid=gid;m.uname='';m.gname='';return m
 with tarfile.open(fileobj=packed,mode='w') as archive:
  for p in sorted(Path('original-bundles').glob('*.bundle')):archive.add(p,arcname=p.name,recursive=False,filter=owner)
 call('shell','-T','run-as',PKG,'tar','-C',ROOT+'/original-bundles','-xf','-',input=packed.getvalue());receipt['pushed_tar_bytes']=packed.tell();del packed
 print('SOURCE_TRANSFER '+json.dumps({'bundles':len(list(Path('original-bundles').glob('*.bundle'))),'archive_bytes':receipt['pushed_tar_bytes'],'protocol':'adb shell-v2 -T binary stdin'}),flush=True)
 for run in json.loads(Path('batch.json').read_text(encoding='utf-8'))['runs']:
  item={'id':run['id'],'captured':False};receipt['runs'].append(item);target=out/run['id'];target.mkdir();runid=None
  try:
   for capture,label in [(False,'diagnostic'),(True,'cycle')]:
    runid=run['id']+'-'+label;request=Path('requests')/(runid+'.json');wanted=json.loads(request.read_text(encoding='utf-8'));assert wanted['runId']==runid and wanted['capture']==capture
    text('shell','am','force-stop',PKG);raw_request=request.read_bytes();call('shell','-T','run-as',PKG,'tee',ROOT+'/request.json',input=raw_request)
    received=call('exec-out','run-as',PKG,'cat',ROOT+'/request.json').stdout
    assert received==raw_request,'Request transfer differs: '+str(len(received))+'/'+str(len(raw_request))
    print('START_NATIVE '+runid+' request_bytes='+str(len(received)),flush=True)
    text('shell','am','start','-W','-n',component)
    done=wait_done(runid);item[label+'_done']=done;assert not done.get('failed'),'Producer failed: '+str(read(runid+'/probe.json'))[:700]
    if not capture:
     raw=call('exec-out','run-as',PKG,'cat',ROOT+'/output/'+runid+'/diagnostic.png').stdout;(target/'diagnostic.png').write_bytes(raw);pixels=inspect(raw);item['diagnostic_pixels']=pixels;assert not pixels['flag_engine_error_magenta'] and pixels['foreground_pixels']>1000,'Magenta or blank diagnostic rejected'
    else:assert done.get('capture_complete') and done['skinId']==run['id'];item['captured']=True
    text('shell','am','force-stop',PKG);pull_run(runid,target/label)
  except Exception as e:
   item['error']=str(e)
   if runid:
    try:pull_run(runid,target/'failure-outputs')
    except Exception as extra:item['failure_fetch_error']=repr(extra)
  finally:
   pids=text('shell','pidof',PKG,check=False).split()
   if pids:(target/'viewer-logcat.txt').write_bytes(call('logcat','-d','--pid='+pids[0],'-t','600',check=False).stdout)
   call('shell','am','force-stop',PKG,check=False);(out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(item,ensure_ascii=False),flush=True)
finally:
 if installed:call('shell','am','force-stop',PKG,check=False);receipt['uninstall']=text('uninstall',PKG,check=False)
 receipt['viewer_present_after']=text('shell','pm','path',PKG,check=False).startswith('package:');(out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('OWN_TOOL_RETURN '+json.dumps({k:receipt.get(k) for k in ['serial','package','preexisting_target','uninstall','viewer_present_after']}),flush=True)
if not any(r['captured'] for r in receipt['runs']):raise SystemExit(1)
