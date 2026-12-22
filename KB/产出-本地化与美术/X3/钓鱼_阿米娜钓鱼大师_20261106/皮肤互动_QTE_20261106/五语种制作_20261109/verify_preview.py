"""Fresh headless playback, real controls, five-locales and mobile coverage."""
from pathlib import Path
import hashlib,json,subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
O=ROOT/'预览';E=O/'验证';E.mkdir(exist_ok=True)
SRC=O/'阿米娜_五语种_QTE1预览.html'
checks=[];errors=[];requests=[];shots={}
def check(name,ok,detail=None):
    checks.append({'name':name,'passed':bool(ok),'detail':detail})
    if not ok:raise AssertionError(name+': '+str(detail))
def snap(page,name):
    f=E/(name+'.png');page.screenshot(path=str(f));shots[name]=str(f)
def state(p):return p.evaluate('LAYERED_REVIEW.snapshot()')
def ready(p):p.wait_for_function('document.getElementById("film").readyState>=2&&document.getElementById("voice").readyState>=2')
def seek(p,t):
    p.evaluate('(t)=>document.getElementById("film").currentTime=t',t)
    p.wait_for_function('(t)=>!document.getElementById("film").seeking&&Math.abs(document.getElementById("film").currentTime-t)<.12',arg=t)
    p.wait_for_timeout(100)
def select(p,code):
    p.locator('#locale').select_option(code);ready(p)
    check(code+' switch resets playback',state(p)['lang']==code and state(p)['time']<.1 and state(p)['paused'])
def run(args):
    q=subprocess.run(args,capture_output=True)
    if q.returncode:raise RuntimeError(q.stderr.decode('utf-8','replace'))
    return q
q=run(['node','--check',str(E/'player_syntax.js')]);(E/'build.log').write_text('node --check player_syntax.js\nexit=0\n',encoding='utf-8')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    ctx=browser.new_context(viewport={'width':1100,'height':950},record_video_dir=str(E/'continuous_raw'),record_video_size={'width':1100,'height':950})
    page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda x:requests.append(x.url) if x.url.startswith(('http:','https:')) else None)
    page.goto(SRC.as_uri());ready(page)
    check('independent video/audio/UI nodes',all(page.locator('#'+x).count()==1 for x in ['film','voice','uiRoot']))
    check('no QTE text/action button',page.locator('#qte text,#qte button,#stage button').count()==0)
    page.locator('#play').click();page.wait_for_function('LAYERED_REVIEW.snapshot().time>1')
    s=state(page);check('Chinese actual audiovisual playback',not s['paused'] and not s['audioPaused'] and abs(s['time']-s['audioTime'])<.18,s)
    snap(page,'zh-playing')
    page.wait_for_function('LAYERED_REVIEW.snapshot().qteVisible',timeout=30000);snap(page,'desktop-qte')
    check('QTE visible after dialogue',page.locator('#qte').is_visible() and not page.locator('#dialogue').is_visible())
    page.locator('#uiToggle').click();check('UI toggle leaves media playing',not state(page)['uiOn'] and not state(page)['paused'] and not page.locator('#uiRoot').is_visible())
    page.locator('#uiToggle').click();page.wait_for_function('document.getElementById("film").ended',timeout=10000)
    check('end pauses audio',state(page)['paused'] and state(page)['audioPaused'])
    page.locator('#play').click();page.wait_for_function('LAYERED_REVIEW.snapshot().time>.5&&LAYERED_REVIEW.snapshot().time<3')
    check('replay synchronized',abs(state(page)['time']-state(page)['audioTime'])<.18)
    page.locator('#play').click();check('pause both layers',state(page)['paused'] and state(page)['audioPaused'])
    for code in ['en','ru','de','fr','zh']:
        select(page,code);page.locator('#play').click();page.wait_for_function('LAYERED_REVIEW.snapshot().time>1')
        s=state(page);check(code+' actual playback and sync',not s['paused'] and not s['audioPaused'] and abs(s['time']-s['audioTime'])<.18,s)
        page.locator('#play').click();tl=page.evaluate('LAYERED_REVIEW.timeline()')
        check(code+' native full frame',s['videoWidth']==720 and s['videoHeight']==1280)
        for n,cue in enumerate(tl['dialogue']):
            seek(page,cue['start']+.3)
            check(code+' dialogue '+str(n+1),state(page)['dialogueText']==cue['text'] and page.locator('#dialogue').is_visible())
        snap(page,code+'-dialogue3');seek(page,tl['qte']['start']+.5)
        check(code+' graphic QTE',page.locator('#qte').is_visible() and state(page)['dialogueText'] is None)
    page.locator('#mute').click();check('mute real control',state(page)['audioMuted']);page.locator('#mute').click()
    page.locator('#seek').focus();page.keyboard.press('Home');page.keyboard.press('ArrowRight');page.wait_for_timeout(200)
    check('slider actual keyboard input',abs(state(page)['time']-.05)<.08)
    check('no media/script errors',not errors and state(page)['audioError'] is None,errors)
    check('self-contained offline',not requests,requests)
    video=page.video;ctx.close();raw=Path(video.path())
    mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    mp=mobile.new_page();mp.goto(SRC.as_uri());ready(mp)
    for code in ['zh','en','ru','de','fr']:
        select(mp,code);tl=mp.evaluate('LAYERED_REVIEW.timeline()')
        long=max(tl['dialogue'],key=lambda c:len(c['text']));seek(mp,long['start']+.3);snap(mp,'mobile-'+code+'-long')
        dimensions=mp.locator('#line').evaluate('(x)=>({client:x.clientHeight,scroll:x.scrollHeight,width:x.clientWidth,scrollWidth:x.scrollWidth})')
        check(code+' mobile text fits',dimensions['scroll']<=dimensions['client']+1 and dimensions['scrollWidth']<=dimensions['width']+1,dimensions)
        check(code+' mobile page fits',mp.evaluate('document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight+2'))
    seek(mp,tl['qte']['start']+.5);snap(mp,'mobile-qte');check('mobile QTE',mp.locator('#qte').is_visible())
    mobile.close();browser.close()
rec=E/'五语预览_连续操作.mp4'
run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(raw),'-an','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p',str(rec)])
run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(rec),'-f','null','-'])
targets={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in [SRC,O/'五语时间轴_UI侧.json',ROOT/'build_preview.py']}
(E/'交互验收.json').write_text(json.dumps({'checks':checks,'errors':errors,'screenshots':shots,'tested_targets':targets,'recording':str(rec),'capture_kind':'continuous','audio_note':'Recording is silent browser capture. Actual independent audio element playback and clock checked, voice performance user pending.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':len(checks),'recording':str(rec),'shots':shots},ensure_ascii=False))
