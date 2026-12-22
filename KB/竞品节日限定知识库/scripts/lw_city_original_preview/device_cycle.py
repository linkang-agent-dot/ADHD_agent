"""Fresh owned viewer: diagnostic -> reviewed native capture request -> collect -> remove own app."""
import hashlib,json,os,subprocess,time
from pathlib import Path
from png_probe import inspect
PKG='com.tap4fun.lwcityoriginal';ROOT='/sdcard/Android/data/'+PKG+'/files';out=Path('out');out.mkdir(exist_ok=True)
adb=os.environ['AWM_ADB'];serial=os.environ['ANDROID_SERIAL'];installed=False
receipt={'serial':serial,'job':os.environ.get('AWM_JOB_ID'),'package':PKG,'game_client_installed':False,'accepted_media':False}
def call(*args,check=True,input=None):
    r=subprocess.run([adb,'-s',serial,*args],input=input,capture_output=True,timeout=120)
    if check and r.returncode:raise RuntimeError(str(args[:2])+': '+r.stderr.decode('utf-8','replace')[:250])
    return r
def text(*a,check=True):return call(*a,check=check).stdout.decode('utf-8','replace').strip()
def read_json(name):
    r=call('exec-out','run-as',PKG,'cat',ROOT+'/output/'+name,check=False)
    try:return json.loads(r.stdout) if r.returncode==0 else None
    except ValueError:return None
def wait_done(capture=False):
    start=time.monotonic()
    while time.monotonic()-start<190:
        data=read_json('done.json')
        if data and data.get('done') and (data.get('failed') or not capture or data.get('capture_complete')):return data
        time.sleep(1)
    raise RuntimeError('Fresh matching capture completion not observed')
try:
    identity=json.loads(Path('input.json').read_text(encoding='utf-8-sig'));apk=Path('LwCityOriginal.apk');assert hashlib.sha256(apk.read_bytes()).hexdigest()==identity['sha256']
    assert not text('shell','pm','path',PKG,check=False).startswith('package:'),'Preexisting viewer: refuse overwrite'
    abi=text('shell','getprop','ro.product.cpu.abilist');assert 'armeabi-v7a' in abi.split(',');receipt['abi']=abi
    text('shell','input','keyevent','KEYCODE_WAKEUP');(out/'install.txt').write_text(text('install',str(apk)),encoding='utf-8');installed=True
    component=text('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER',PKG).splitlines()[-1];assert component.startswith(PKG+'/')
    text('shell','am','start','-W','-n',component);receipt['diagnostic_done']=wait_done()
    assert not receipt['diagnostic_done'].get('failed'),'Producer diagnostic failed'
    raw=call('exec-out','run-as',PKG,'cat',ROOT+'/output/diagnostic.png').stdout;(out/'diagnostic.png').write_bytes(raw);receipt['diagnostic_pixels']=inspect(raw)
    assert not receipt['diagnostic_pixels']['flag_engine_error_magenta'],'Engine magenta diagnostic rejected; no capture'
    assert receipt['diagnostic_pixels']['foreground_pixels']>1000,'Blank diagnostic rejected; no capture'
    text('shell','am','force-stop',PKG)
    request=Path('capture_request.json').read_bytes();wanted=json.loads(request);assert wanted['capture'] and wanted['skinId']=='10007'
    call('shell',"run-as "+PKG+" sh -c 'cat > "+ROOT+"/request.json'",input=request)
    text('shell','am','start','-W','-n',component);done=wait_done(capture=True);receipt['capture_done']=done
    assert done.get('capture_complete') and not done.get('failed') and done['skinId']==wanted['skinId']
    receipt['capture_received']=True
finally:
    if installed:
        call('pull',ROOT+'/output',str(out/'viewer'),check=False)
        pid=text('shell','pidof',PKG,check=False).split()
        if pid:(out/'viewer-logcat.txt').write_bytes(call('logcat','-d','--pid='+pid[0],'-t','1200',check=False).stdout)
        call('shell','am','force-stop',PKG,check=False);receipt['uninstall']=text('uninstall',PKG,check=False)
    receipt['viewer_present_after']=text('shell','pm','path',PKG,check=False).startswith('package:')
    (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
