"""真实浏览器输入验QTE成功/失败/暂停/退出，连续录制本地原型，不冒充Unity实机。"""
from pathlib import Path
import json,time,hashlib,shutil,subprocess
from playwright.sync_api import sync_playwright
O=Path(__file__).resolve().parents[1];V=O/'验证';V.mkdir(exist_ok=True)
SRC=O/'周末审稿_皮肤与QTE_单文件.html'
checks=[];shots={};errors=[];external=[]
def record(name,passed,detail=''):
    checks.append({'name':name,'passed':bool(passed),'detail':detail})
    if not passed:raise AssertionError(name+': '+detail)
def snap(page,name):
    p=V/(name+'.png');page.screenshot(path=str(p));shots[name]=str(p)
def state(page):return page.evaluate('QTE_REVIEW.snapshot()')
def wait_state(page,name,timeout=10000):page.wait_for_function('(x)=>QTE_REVIEW.snapshot().state===x',arg=name,timeout=timeout)
def start_hook(page,keyboard=False):
    page.locator('#control [data-action="start"],#control [data-action="restart"]').first.click()
    wait_state(page,'hook')
    if keyboard:page.keyboard.press('Space')
    else:page.locator('#hookButton').click()
    wait_state(page,'reel')
def balance(page,keyboard=False):
    box=page.locator('#holdButton').bounding_box();page.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2)
    pressed=False;start=time.monotonic()
    while time.monotonic()-start<12:
        s=state(page)
        if s['state']!='reel':break
        want=True if s['tension']<.46 else False if s['tension']>.64 else pressed
        if not s['events'] or not any(e['type'] in ('hold-start','key-hold') for e in s['events'][-8:]):want=True
        if want!=pressed:
            (page.keyboard.down('Space') if keyboard else page.mouse.down()) if want else (page.keyboard.up('Space') if keyboard else page.mouse.up())
            pressed=want
        page.wait_for_timeout(55)
    if pressed:page.keyboard.up('Space') if keyboard else page.mouse.up()
    wait_state(page,'success',3000)
    return state(page)

syntax=subprocess.run(['node','--check',str(O/'工具/qte.js')],capture_output=True,text=True)
(V/'build.log').write_text('Browser prototype JavaScript syntax check\nexit='+str(syntax.returncode)+'\n'+syntax.stdout+syntax.stderr,encoding='utf-8')
record('JavaScript语法检查',syntax.returncode==0)
iso=V/'隔离单文件';iso.mkdir(exist_ok=True);shutil.copy2(SRC,iso/SRC.name)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    context=browser.new_context(viewport={'width':1440,'height':1100},record_video_dir=str(V/'continuous_raw'),record_video_size={'width':1440,'height':1100},reduced_motion='reduce')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.goto(SRC.as_uri()+'?test=1',wait_until='load');page.wait_for_function('QTE_REVIEW && document.querySelector("#stageImage").naturalWidth>0')
    record('图片均内嵌且完整载入',page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/")&&x.naturalWidth>0)'))
    record('桌面无横向溢出',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    snap(page,'opening')
    page.locator('.intro [data-action="skin"]').click();snap(page,'skin');page.locator('#skinDialog [data-action="close-skin"]').click()
    page.locator('#control [data-action="start"]').click();wait_state(page,'hook');snap(page,'hook');page.locator('#hookButton').click();wait_state(page,'reel');snap(page,'reel')
    page.locator('[data-action="pause"]').click();before=state(page);snap(page,'paused');page.wait_for_timeout(500);after=state(page)
    record('暂停冻结张力、进度和计时且释放长按',before['paused'] and after['paused'] and abs(before['age']-after['age'])<.001 and before['progress']==after['progress'] and not after['held'])
    page.locator('#pauseDialog [data-action="resume"]').click();record('恢复保留同一阶段',state(page)['state']=='reel' and not state(page)['paused'])
    result=balance(page);snap(page,'success')
    record('真实鼠标长按/松开可完成收线',result['state']=='success' and any(x['type']=='hold-start' for x in result['events']) and any(x['type']=='hold-end' for x in result['events']))
    if page.evaluate('MEDIA.success'):
        page.wait_for_function('document.querySelector("#successVideo").currentTime>.15',timeout=12000)
        record('成功演出实际播放',page.evaluate('document.querySelector("#successVideo").videoWidth>0'))
        page.wait_for_timeout(1500);snap(page,'success')
        page.evaluate('window.dispatchEvent(new Event("blur"))');at=page.evaluate('document.querySelector("#successVideo").currentTime');page.wait_for_timeout(350)
        record('成功演出失焦也暂停',state(page)['paused'] and abs(page.evaluate('document.querySelector("#successVideo").currentTime')-at)<.08)
        page.locator('#pauseDialog [data-action="resume"]').click()
    page.locator('#control [data-action="restart"]').click();wait_state(page,'failure',9000);snap(page,'failure')
    record('未点击提竿触发失手并可重试',any(x['type']=='failure' and x['detail']=='missed_hook' for x in state(page)['events']))
    start_hook(page,keyboard=True);balance(page,keyboard=True)
    record('空格键提竿与长按同样可完成',any(x['type']=='key-hold' for x in state(page)['events']))
    start_hook(page);box=page.locator('#holdButton').bounding_box();page.mouse.move(box['x']+15,box['y']+20);page.mouse.down();wait_state(page,'failure',7000);page.mouse.up()
    record('持续拉紧触发失手',any(x['type']=='failure' and x['detail']=='line_too_tight' for x in state(page)['events']))
    start_hook(page);page.locator('#exitButton').click();b=state(page);page.wait_for_timeout(300)
    record('退出确认期间不会暗中推进',state(page)['paused'] and state(page)['age']==b['age'])
    page.locator('#exitDialog [data-action="cancel-exit"]').click();record('取消退出恢复当前阶段',not state(page)['paused'] and state(page)['state']=='reel')
    page.locator('#exitButton').click();page.locator('#exitDialog [data-action="confirm-exit"]').click();snap(page,'exit')
    record('确认退出清理输入与播放',state(page)['state']=='closed' and not state(page)['held'] and page.evaluate('[...document.querySelectorAll("video")].every(v=>v.paused)'))
    page.locator('#control [data-action="start"]').click();wait_state(page,'hook');page.locator('#hookButton').click();wait_state(page,'reel')
    page.evaluate('window.dispatchEvent(new Event("blur"))');record('失焦自动暂停',state(page)['paused'] and state(page)['modalKind']=='pause');page.locator('#pauseDialog [data-action="leave"]').click()
    record('无页面异常',not errors,str(errors));record('无外部请求',not external,str(external))
    video=page.video;context.close();raw=Path(video.path())
    mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce')
    mp=mobile.new_page();mp.goto((iso/SRC.name).as_uri()+'?test=1',wait_until='load');mp.wait_for_function('QTE_REVIEW&&document.querySelector("#stageImage").naturalWidth>0');snap(mp,'mobile')
    record('隔离单文件手机完整展示',mp.evaluate('document.documentElement.scrollWidth<=innerWidth') and mp.locator('img').evaluate_all('(xs)=>xs.every(x=>x.naturalWidth>0)'))
    mp.locator('#control [data-action="start"]').tap();wait_state(mp,'hook');mp.locator('#hookButton').tap();wait_state(mp,'reel')
    cdp=mobile.new_cdp_session(mp);rect=mp.locator('#holdButton').bounding_box();cx=rect['x']+rect['width']/2;cy=rect['y']+rect['height']/2;down=False;begin=time.monotonic()
    while time.monotonic()-begin<12:
        s=state(mp)
        if s['state']!='reel':break
        want=True if s['tension']<.46 else False if s['tension']>.64 else down
        if not any(e['type']=='hold-start' for e in s['events']):want=True
        if want!=down:
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart' if want else 'touchEnd','touchPoints':[{'x':cx,'y':cy,'id':0}] if want else []});down=want
        mp.wait_for_timeout(60)
    if down:cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    wait_state(mp,'success',3000);record('原生触屏长按/松开完成QTE',state(mp)['state']=='success')
    mobile.close();browser.close()

ffmpeg=shutil.which('ffmpeg')
if not ffmpeg:raise RuntimeError('ffmpeg未找到，连续原型录像仍保留：'+str(raw))
rec=V/'QTE_浏览器连续操作验收.mp4'
proc=subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(raw),'-an','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p',str(rec)],capture_output=True,text=True)
record('连续录屏转码可读',proc.returncode==0,proc.stderr)
targets={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [O/'工具/demo.template.html',O/'工具/qte.js',O/'工具/build_review.py',SRC]}
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'recording':str(rec),'raw_recording':str(raw),'errors':errors,'external_requests':external,'targets':targets}
(V/'交互验收.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'recording':str(rec)},ensure_ascii=False))
