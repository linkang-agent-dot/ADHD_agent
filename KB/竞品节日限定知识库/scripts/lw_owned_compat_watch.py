"""Dismiss only the owned viewer's OS compatibility dialog; no mirror or setting changes."""
import json,re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
ADB='/Users/tap4fun/bin/adb';PKG='com.tap4fun.lwcityoriginal';serials=['R5CR30YEZ2F','RFCW70RHYGA']
out=Path('out');out.mkdir(exist_ok=True);events=[];started=time.monotonic();active=set(serials);counts={s:0 for s in serials}
def call(serial,*args,check=True):
    result=subprocess.run([ADB,'-s',serial,*args],timeout=20,capture_output=True)
    if check:result.check_returncode()
    return result.stdout.decode('utf-8','replace')
def ui(serial):
    path='/data/local/tmp/lw_compat_01a1f32a_'+serial+'.xml'
    call(serial,'shell','uiautomator','dump',path)
    text=call(serial,'exec-out','cat',path)
    root=ET.fromstring(text[text.index('<?xml'):text.rindex('</hierarchy>')+len('</hierarchy>')])
    return text,list(root.iter('node'))
while active and time.monotonic()-started<580:
    for serial in list(active):
        if not call(serial,'shell','pm','path',PKG,check=False).startswith('package:'):
            active.remove(serial);continue
        activity=call(serial,'shell','dumpsys','activity','activities')
        if not any(PKG in line for line in activity.splitlines() if 'ResumedActivity' in line):continue
        before,nodes=ui(serial)
        if not any(n.get('text')=='LW Original City Probe' for n in nodes):continue
        if not any(n.get('resource-id')=='android:id/message' and ('不兼容' in n.get('text','') or "isn't compatible" in n.get('text','')) for n in nodes):continue
        buttons=[n for n in nodes if n.get('resource-id')=='android:id/button1' and n.get('text') in ['OK','确定']]
        assert len(buttons)==1 and counts[serial]<16
        numbers=list(map(int,re.findall(r'\d+',buttons[0].get('bounds',''))));assert len(numbers)==4
        x0,y0,x1,y1=numbers;assert 0<=x0<x1 and 0<=y0<y1
        counts[serial]+=1;prefix=out/(serial+'_'+str(counts[serial]));prefix.with_suffix('.before.xml').write_text(before,encoding='utf-8')
        # Coordinates come from this fresh OS button node, not a screenshot or guessed position.
        call(serial,'shell','input','tap',str((x0+x1)//2),str((y0+y1)//2));time.sleep(.5)
        after,_=ui(serial);prefix.with_suffix('.after.xml').write_text(after,encoding='utf-8')
        gone='不兼容' not in after and "isn't compatible" not in after
        event={'serial':serial,'package':PKG,'target_id':'android:id/button1','target_text':buttons[0].get('text'),'source_bounds':numbers,'dismissed':gone,'mirror_created':False,'settings_changed':False}
        events.append(event);(out/'events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(event,ensure_ascii=False),flush=True)
        assert gone,'Fresh exact button click did not dismiss; stop instead of blind retry'
    time.sleep(2)
(out/'receipt.json').write_text(json.dumps({'events':events,'remaining_owned_packages':sorted(active),'elapsed_s':time.monotonic()-started,'mirror_created':False,'settings_changed':False},ensure_ascii=False,indent=2),encoding='utf-8')
