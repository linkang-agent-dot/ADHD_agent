"""One visible game tap, bound to our running job, fresh screen, live foreground and dimensions."""
import argparse,hashlib,json,subprocess,time,os
from datetime import datetime
from pathlib import Path
from PIL import Image
ap=argparse.ArgumentParser(__doc__)
for k in ['job','serial','package','intent']:ap.add_argument('--'+k,required=True)
ap.add_argument('--screen',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--tap',type=int,nargs=2,required=True)
a=ap.parse_args();assert a.screen.is_file() and time.time()-a.screen.stat().st_mtime<90 and not a.out.exists()
assert a.out.suffix=='.json' and a.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
meta=json.loads(a.screen.with_suffix('.meta.json').read_text(encoding='utf-8'))
assert meta['job']==a.job and meta['serial']==a.serial and meta['package']==a.package and meta['privacy_check_safe']
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
def call(*args):return subprocess.check_output([awm,*args],text=True,encoding='utf-8').strip()
s=json.loads(call('status',a.job,'--json'));assert s['state']=='running' and s['device']['serial']==a.serial
d=next(x for x in json.loads(call('devices','--json')) if x['serial']==a.serial);assert d.get('job')==a.job
ui=json.loads(call('device','ui',a.serial,'--json'));packages=set();risky=False
def walk(n):
    global risky
    if isinstance(n,dict):
        if n.get('package'):packages.add(n['package'])
        if str(n.get('password','')).lower()=='true' or '@' in str(n.get('text','')):risky=True
        for v in n.values():walk(v)
    elif isinstance(n,list):
        for v in n:walk(v)
walk(ui)
assert a.package in packages and packages.issubset({a.package,'com.android.systemui'}) and not risky,'Live foreground is not a safe game screen; no tap'
with Image.open(a.screen) as im:width,height=im.size
assert ui['deviceWidth']==width and ui['deviceHeight']==height,'Coordinate spaces differ; no tap'
assert 0<=a.tap[0]<width and 0<=a.tap[1]<height
call('device','tap',a.serial,*map(str,a.tap))
a.out.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'job':a.job,'serial':a.serial,'package':a.package,'intent':a.intent,'point':a.tap,'pre_screen':str(a.screen),'pre_screen_sha256':hashlib.sha256(a.screen.read_bytes()).hexdigest(),'live_packages':sorted(packages),'dimensions':[width,height],'normal_visible_input_only':True},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'action_record':str(a.out),'point':a.tap,'live_foreground_verified':True},ensure_ascii=False))
