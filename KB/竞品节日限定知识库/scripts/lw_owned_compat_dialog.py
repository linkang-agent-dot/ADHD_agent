"""No mirror: dismiss only our temporary viewer compatibility OK dialog on our leased Fold."""
import json,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
ADB='/Users/tap4fun/bin/adb';SERIAL='RFCW70RHYGA';PKG='com.tap4fun.lwcityoriginal'
out=Path('out');out.mkdir(exist_ok=True)
def call(*args):
    return subprocess.check_output([ADB,'-s',SERIAL,*args],timeout=20).decode('utf-8','replace')
activity=call('shell','dumpsys','activity','activities')
assert any(PKG in line for line in activity.splitlines() if 'ResumedActivity' in line),'Owned package is not resumed; no input sent'
UI='/data/local/tmp/lw_compat_01a1f32a_fold.xml'
call('shell','uiautomator','dump',UI);before=call('exec-out','cat',UI);(out/'before.xml').write_text(before,encoding='utf-8')
root=ET.fromstring(before[before.index('<?xml'):before.rindex('</hierarchy>')+len('</hierarchy>')]);nodes=list(root.iter('node'))
assert any(n.get('text')=='LW Original City Probe' for n in nodes)
assert any(n.get('resource-id')=='android:id/message' and ('不兼容' in n.get('text','') or "isn't compatible" in n.get('text','')) for n in nodes)
assert sum(n.get('resource-id')=='android:id/button1' and n.get('text') in ['OK','确定'] for n in nodes)==1
call('shell','input','keyevent','KEYCODE_ENTER');time.sleep(1)
call('shell','uiautomator','dump',UI);after=call('exec-out','cat',UI);(out/'after.xml').write_text(after,encoding='utf-8')
assert '不兼容' not in after and "isn't compatible" not in after,'Compatibility dialog remains; do not retry blindly'
(out/'receipt.json').write_text(json.dumps({'serial':SERIAL,'package':PKG,'input':'KEYCODE_ENTER','compatibility_dialog_dismissed':True,'mirror_created':False,'settings_changed':False}),encoding='utf-8')
print('OWNED_COMPAT_DIALOG_DISMISSED')
