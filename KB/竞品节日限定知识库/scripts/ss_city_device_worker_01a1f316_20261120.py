"""Own SS source-rendering tool only. Original game APK is never installed."""
import os,json,subprocess,time,hashlib,tarfile,io,shutil
from pathlib import Path,PurePosixPath
from png_probe import inspect
PKG='com.tap4fun.ssoriginal';ROOT='files';adb=os.environ['AWM_ADB'];serial=os.environ['ANDROID_SERIAL'];out=Path('out');out.mkdir(exist_ok=True);installed=False
receipt={'serial':serial,'job':os.environ.get('AWM_JOB_ID'),'package':PKG,'authority':'leader07:10 permits own rendering/probe tool, no game APK; uninstall and return after use','game_client_installed':False,'accepted_media':False,'runs':[]}
def call(*args,check=True,input=None,timeout=300):
 r=subprocess.run([adb,'-s',serial,*args],input=input,capture_output=True,timeout=timeout)
 if check and r.returncode:raise RuntimeError(str(args[:5])+': '+r.stderr.decode('utf-8','replace')[:500])
 return r
def text(*args,check=True):return call(*args,check=check).stdout.decode('utf-8','replace').strip()
def read(runid,name):
 r=call('exec-out','run-as',PKG,'cat',ROOT+'/output/'+runid+'/'+name,check=False)
 try:return json.loads(r.stdout) if r.returncode==0 else None
 except ValueError:return None
def wait(runid):
 start=time.monotonic()
 while time.monotonic()-start<360:
  done=read(runid,'done.json')
  if done and done.get('done'):return done
  time.sleep(1)
 raise RuntimeError('No fresh completion '+runid)
def pull(runid,dest):
 raw=call('exec-out','run-as',PKG,'tar','-C',ROOT+'/output/'+runid,'-cf','-','.').stdout;dest.mkdir(parents=True,exist_ok=True);base=dest.resolve()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:*') as archive:
  for m in archive:
   p=PurePosixPath(m.name);assert not p.is_absolute() and '..' not in p.parts and not m.issym() and not m.islnk();target=dest/Path(*p.parts);assert target.resolve().is_relative_to(base)
   if m.isdir():target.mkdir(parents=True,exist_ok=True)
   elif m.isfile():
    target.parent.mkdir(parents=True,exist_ok=True)
    with archive.extractfile(m) as src,target.open('wb') as f:shutil.copyfileobj(src,f)
try:
 identity=json.loads(Path('input.json').read_text(encoding='utf-8'));apk=Path('SsOriginalCapture.apk');assert hashlib.sha256(apk.read_bytes()).hexdigest()==identity['sha256']
 receipt['preexisting_target']=text('shell','pm','path',PKG,check=False).startswith('package:');assert not receipt['preexisting_target'],'Refuse preexisting own tool'
 assert 'armeabi-v7a' in text('shell','getprop','ro.product.cpu.abilist').split(',');receipt['df_before']=text('shell','df','-k','/data');text('shell','input','keyevent','KEYCODE_WAKEUP');receipt['install']=text('install',str(apk));installed=True
 component=text('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER',PKG).splitlines()[-1];assert component.startswith(PKG+'/')
 text('shell','run-as',PKG,'mkdir','-p',ROOT+'/original-bundles');uid=int(text('shell','run-as',PKG,'id','-u'));gid=int(text('shell','run-as',PKG,'id','-g'));buf=io.BytesIO()
 def owner(m):m.uid=uid;m.gid=gid;m.uname='';m.gname='';return m
 with tarfile.open(fileobj=buf,mode='w') as archive:
  for p in sorted(Path('original-bundles').glob('*.unity3d')):archive.add(p,arcname=p.name,recursive=False,filter=owner)
 receipt['source_files']=len(list(Path('original-bundles').glob('*.unity3d')));receipt['source_tar_bytes']=buf.tell();call('shell','-T','run-as',PKG,'tar','-C',ROOT+'/original-bundles','-xf','-',input=buf.getvalue());del buf
 print('SOURCE_TRANSFER '+json.dumps({'files':receipt['source_files'],'tar_bytes':receipt['source_tar_bytes'],'protocol':'shell-v2 -T binary stdin'}),flush=True)
 batch=json.loads(Path('batch.json').read_text(encoding='utf-8'))
 for run in batch['runs']:
  item={'id':run['id'],'captured':False};receipt['runs'].append(item);target=out/run['id'];target.mkdir();runid=None
  try:
   for capture,label in (((False,'diagnostic'),) if batch.get('diagnostic_only') else ((False,'diagnostic'),(True,'cycle'))):
    runid=run['id']+'-'+label;request=Path('requests')/(runid+'.json');cfg=json.loads(request.read_text(encoding='utf-8'));assert cfg['runId']==runid and cfg['capture']==capture
    text('shell','am','force-stop',PKG);raw=request.read_bytes();call('shell','-T','run-as',PKG,'tee',ROOT+'/request.json',input=raw);assert call('exec-out','run-as',PKG,'cat',ROOT+'/request.json').stdout==raw
    print('START_NATIVE '+runid,flush=True);text('shell','am','start','-W','-n',component);done=wait(runid);item[label+'_done']=done
    if done.get('failed'):raise RuntimeError('Producer failed: '+str(read(runid,'probe.json'))[:1600])
    text('shell','am','force-stop',PKG);pull(runid,target/label);probe=json.loads((target/label/'probe.json').read_text(encoding='utf-8'));assert probe['skinId']==run['id'] and probe['missingScripts']==0
    if not capture:
     raw=(target/label/'frames/frame_000000.png').read_bytes();pixels=inspect(raw);item['diagnostic_pixels']=pixels;assert not pixels['flag_engine_error_magenta'] and pixels['foreground_pixels']>100,'Magenta or blank native diagnostic'
    else:
     frames=list((target/label/'frames').glob('frame_*.png'));assert len(frames)==probe['frames'] and len(frames)>=int(cfg['seconds']*cfg['fps']);item['captured']=True;item['frame_count']=len(frames)
  except Exception as exc:
   item['error']=str(exc)
   if runid:
    try:pull(runid,target/'failure-outputs')
    except Exception as extra:item['failure_fetch_error']=str(extra)
  finally:
   pids=text('shell','pidof',PKG,check=False).split()
   if pids:(target/'viewer-logcat.txt').write_bytes(call('logcat','-d','--pid='+pids[0],'-t','600',check=False).stdout)
   call('shell','am','force-stop',PKG,check=False);(out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(item,ensure_ascii=False),flush=True)
finally:
 if installed:call('shell','am','force-stop',PKG,check=False);receipt['uninstall']=text('uninstall',PKG,check=False)
 receipt['viewer_present_after']=text('shell','pm','path',PKG,check=False).startswith('package:');(out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('OWN_TOOL_RETURN '+json.dumps({k:receipt.get(k) for k in ('serial','package','preexisting_target','uninstall','viewer_present_after')}),flush=True)
if not any((r.get('diagnostic_pixels') and not r.get('error')) if batch.get('diagnostic_only') else r['captured'] for r in receipt['runs']):raise SystemExit(1)
