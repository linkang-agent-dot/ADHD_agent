"""One owned tool install, six exact original roots, isolated output IDs, always uninstall."""
import hashlib,json,os,subprocess,time
from pathlib import Path
from png_probe import inspect
PKG='com.tap4fun.lwcityhalf01a1f316';ROOT='/sdcard/Android/data/'+PKG+'/files'
adb=os.environ['AWM_ADB'];serial=os.environ['ANDROID_SERIAL'];out=Path('out');out.mkdir(exist_ok=True)
receipt={'serial':serial,'job':os.environ.get('AWM_JOB_ID'),'package':PKG,'game_client_installed':False,'accepted_media':False,'runs':[]};installed=False
def call(*args,check=True):
    r=subprocess.run([adb,'-s',serial,*args],capture_output=True,timeout=150)
    if check and r.returncode:raise RuntimeError(str(args[:3])+': '+r.stderr.decode('utf-8','replace')[:300])
    return r
def text(*args,check=True):return call(*args,check=check).stdout.decode('utf-8','replace').strip()
def read(name):
    r=call('exec-out','run-as',PKG,'cat',ROOT+'/output/'+name,check=False)
    try:return json.loads(r.stdout) if r.returncode==0 else None
    except ValueError:return None
def wait_done(runid):
    start=time.monotonic()
    while time.monotonic()-start<240:
        result=read(runid+'/done.json')
        if result and result.get('done'):return result
        time.sleep(1)
    raise RuntimeError('No fresh completion for '+runid)
try:
    identity=json.loads(Path('input.json').read_text(encoding='utf-8'));apk=Path('LwCityOriginal.apk');assert hashlib.sha256(apk.read_bytes()).hexdigest()==identity['sha256']
    assert not text('shell','pm','path',PKG,check=False).startswith('package:'),'Preexisting viewer: refuse overwrite'
    assert 'armeabi-v7a' in text('shell','getprop','ro.product.cpu.abilist').split(',')
    text('shell','input','keyevent','KEYCODE_WAKEUP');receipt['install']=text('install',str(apk));installed=True
    component=text('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER',PKG).splitlines()[-1];assert component.startswith(PKG+'/')
    text('shell','run-as',PKG,'mkdir','-p',ROOT+'/original-bundles')
    receipt['push_bundles']=text('push','original-bundles',ROOT+'/')[-1000:]
    manifest=json.loads(Path('batch.json').read_text(encoding='utf-8'))
    for run in manifest['runs']:
        item={'id':run['id'],'captured':False};receipt['runs'].append(item);target=out/run['id'];target.mkdir()
        try:
            for capture,label in [(False,'diagnostic'),(True,'cycle')]:
                runid=run['id']+'-'+label;request=Path('requests')/(runid+'.json');wanted=json.loads(request.read_text(encoding='utf-8'))
                assert wanted['runId']==runid and wanted['capture']==capture
                text('shell','am','force-stop',PKG);text('push',str(request),ROOT+'/request.json');text('shell','am','start','-W','-n',component)
                done=wait_done(runid);item[label+'_done']=done;assert not done.get('failed'),'Producer failed: '+str(read(runid+'/probe.json'))[:600]
                if not capture:
                    raw=call('exec-out','run-as',PKG,'cat',ROOT+'/output/'+runid+'/diagnostic.png').stdout
                    (target/'diagnostic.png').write_bytes(raw);pixels=inspect(raw);item['diagnostic_pixels']=pixels
                    assert not pixels['flag_engine_error_magenta'] and pixels['foreground_pixels']>1000,'Magenta or blank diagnostic rejected'
                else:
                    assert done.get('capture_complete') and done['skinId']==run['id']
                    item['captured']=True
                text('shell','am','force-stop',PKG);call('pull',ROOT+'/output/'+runid,str(target/label))
        except Exception as exc:
            item['error']=str(exc);call('pull',ROOT+'/output/'+runid,str(target/'failure-outputs'),check=False)
        finally:
            pid=text('shell','pidof',PKG,check=False).split()
            if pid:(target/'viewer-logcat.txt').write_bytes(call('logcat','-d','--pid='+pid[0],'-t','600',check=False).stdout)
            call('shell','am','force-stop',PKG,check=False)
            (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(item,ensure_ascii=False),flush=True)
finally:
    if installed:
        call('shell','am','force-stop',PKG,check=False);receipt['uninstall']=text('uninstall',PKG,check=False)
    receipt['viewer_present_after']=text('shell','pm','path',PKG,check=False).startswith('package:')
    (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
if not any(r['captured'] for r in receipt['runs']):raise SystemExit(1)
