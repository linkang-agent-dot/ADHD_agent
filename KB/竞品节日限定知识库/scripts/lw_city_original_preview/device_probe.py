"""One owned viewer only; existing target refuses overwrite, original games untouched."""
import hashlib,json,os,subprocess,time
from pathlib import Path
PKG='com.tap4fun.lwcityoriginal';ROOT='/sdcard/Android/data/'+PKG+'/files/output'
out=Path('out');out.mkdir(exist_ok=True);adb=os.environ['AWM_ADB'];serial=os.environ['ANDROID_SERIAL'];installed=False
receipt={'serial':serial,'job':os.environ.get('AWM_JOB_ID'),'package':PKG,'diagnostic_only':True,'original_game_installed':False}
def call(*a,check=True):
    r=subprocess.run([adb,'-s',serial,*a],capture_output=True,timeout=90)
    if check and r.returncode:raise RuntimeError(str(a[:2])+': '+r.stderr.decode('utf-8','replace')[:300])
    return r
def text(*a,check=True):return call(*a,check=check).stdout.decode('utf-8','replace').strip()
try:
    expected=json.loads(Path('input.json').read_text());apk=Path('LwCityOriginal.apk');assert hashlib.sha256(apk.read_bytes()).hexdigest()==expected['sha256']
    if text('shell','pm','path',PKG,check=False).startswith('package:'):raise RuntimeError('Preexisting viewer; do not overwrite or launch')
    abi=text('shell','getprop','ro.product.cpu.abilist');receipt['abi']=abi;assert 'armeabi-v7a' in abi.split(',')
    text('shell','input','keyevent','KEYCODE_WAKEUP')
    (out/'install.txt').write_text(text('install',str(apk)),encoding='utf-8');installed=True
    component=text('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER',PKG).splitlines()[-1];assert component.startswith(PKG+'/')
    (out/'start.txt').write_text(text('shell','am','start','-W','-n',component),encoding='utf-8')
    start=time.monotonic();done=None
    while time.monotonic()-start<100:
        r=call('exec-out','run-as',PKG,'cat',ROOT+'/done.json',check=False)
        if r.returncode==0:
            try:done=json.loads(r.stdout)
            except ValueError:pass
            if isinstance(done,dict) and done.get('done'):break
        time.sleep(2)
    receipt['done']=done
    text('pull',ROOT,str(out/'viewer'),check=False)
    (out/'screen.png').write_bytes(call('exec-out','screencap','-p').stdout)
    pid=text('shell','pidof',PKG,check=False).split()
    if pid:(out/'viewer-logcat.txt').write_bytes(call('logcat','-d','--pid='+pid[0],'-t','1200',check=False).stdout)
    receipt['finished']=bool(done and done.get('done'))
finally:
    if installed:
        call('shell','am','force-stop',PKG,check=False)
        receipt['uninstall']=text('uninstall',PKG,check=False)
    receipt['viewer_present_after']=text('shell','pm','path',PKG,check=False).startswith('package:')
    (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
