from pathlib import Path
import json, hashlib, subprocess, time
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
O=ROOT/'分层预览';E=O/'验证'
SRC=O/'先别松手_分层有声预览.html'
checks=[];errors=[];requests=[];shots={}
def record(name,ok,detail=None):
    checks.append({'name':name,'passed':bool(ok),'detail':detail})
    if not ok:raise AssertionError(name+': '+str(detail))
def snap(page,name):
    f=E/(name+'.png');page.screenshot(path=str(f));shots[name]=str(f)
def state(page):return page.evaluate('LAYERED_REVIEW.snapshot()')
def seek(page,t):
    page.evaluate('(t)=>document.getElementById("film").currentTime=t',t)
    page.wait_for_function('(t)=>Math.abs(document.getElementById("film").currentTime-t)<.15',arg=t)
    page.wait_for_timeout(120)

r=subprocess.run(['node','--check',str(E/'player_syntax.js')],capture_output=True)
(E/'build.log').write_text('node --check player_syntax.js\nexit='+str(r.returncode)+'\n'+r.stdout.decode('utf-8','replace')+r.stderr.decode('utf-8','replace'),encoding='utf-8')
record('JavaScript语法',r.returncode==0)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    ctx=b.new_context(viewport={'width':1280,'height':980},record_video_dir=str(E/'continuous_raw'),record_video_size={'width':1280,'height':980})
    page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.goto(SRC.as_uri(),wait_until='load')
    page.wait_for_function('LAYERED_REVIEW&&document.getElementById("film").readyState>=2&&document.getElementById("voice").readyState>=2')
    record('干净视频与UI独立节点',page.locator('#film').count()==1 and page.locator('#uiRoot').count()==1 and page.locator('#voice').count()==1)
    record('整幅视频尺寸',state(page)['videoWidth']==720 and state(page)['videoHeight']==1280)
    page.locator('#play').click();page.wait_for_function('LAYERED_REVIEW.snapshot().time>=2')
    snap(page,'desktop-dialogue');s=state(page)
    record('真实播放显示第一句',s['dialogueText']=='来，帮我握一下。' and page.locator('#dialogue').is_visible() and not s['paused'] and not s['audioPaused'],s)
    record('声音与视频同钟',abs(s['time']-s['audioTime'])<.18,s)
    page.wait_for_function('LAYERED_REVIEW.snapshot().time>=6.2');snap(page,'desktop-dialogue2')
    record('第二句按时替换',state(page)['dialogueText']=='另一只手，扶这里。')
    page.wait_for_function('LAYERED_REVIEW.snapshot().time>=10.2');snap(page,'desktop-playerline')
    record('玩家句只显示字幕',state(page)['dialogueText']=='你这样，我看不见浮漂。')
    page.wait_for_function('LAYERED_REVIEW.snapshot().time>=13.5');snap(page,'desktop-dialogue3')
    record('第三句按时替换',state(page)['dialogueText']=='那我往前一点？')
    page.wait_for_function('LAYERED_REVIEW.snapshot().time>=16.5');snap(page,'desktop-qte')
    record('QTE独立图形出现',state(page)['qteVisible'] and page.locator('#qte').is_visible() and state(page)['dialogueText'] is None)
    page.locator('#uiToggle').click();snap(page,'desktop-ui-off')
    record('真实点击可隐藏UI而视频继续',not state(page)['uiOn'] and not state(page)['paused'] and page.locator('#uiRoot').evaluate('(e)=>getComputedStyle(e).display')=='none')
    page.locator('#uiToggle').click();page.wait_for_function('document.getElementById("film").ended',timeout=10000)
    page.wait_for_timeout(150)
    record('片尾不串跑音轨',state(page)['paused'] and state(page)['audioPaused'])
    page.locator('#play').click();page.wait_for_function('LAYERED_REVIEW.snapshot().time>.5&&LAYERED_REVIEW.snapshot().time<3')
    record('片尾重播从头同步',abs(state(page)['time']-state(page)['audioTime'])<.18)
    page.locator('#play').click();before=state(page);page.wait_for_timeout(350);after=state(page)
    record('暂停同时冻结画面和声音',after['paused'] and after['audioPaused'] and abs(before['time']-after['time'])<.04 and abs(before['audioTime']-after['audioTime'])<.04)
    # Slider is operated through actual keyboard input; fixed-time seeks below only collect state coverage.
    page.locator('#seek').focus();page.keyboard.press('Home');page.keyboard.press('ArrowRight');page.keyboard.press('ArrowRight');page.wait_for_timeout(200)
    record('真实进度键盘输入同步跳转',abs(state(page)['time']-.1)<.06 and abs(state(page)['time']-state(page)['audioTime'])<.06,state(page))
    seek(page,2);record('回跳对白重新出现',state(page)['dialogueText']=='来，帮我握一下。')
    page.locator('#mute').click();record('真实静音开关',state(page)['audioMuted']);page.locator('#mute').click()
    record('桌面无溢出',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    record('无脚本或媒体错误',not errors and state(page)['audioError'] is None,errors)
    record('单文件无网络依赖',not requests,requests)
    video=page.video;ctx.close();raw=Path(video.path())
    mobile=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    mp=mobile.new_page();mp.goto(SRC.as_uri(),wait_until='load');mp.wait_for_function('document.getElementById("film").readyState>=2&&document.getElementById("voice").readyState>=2')
    mp.locator('#play').tap();mp.wait_for_function('LAYERED_REVIEW.snapshot().time>.5');mp.locator('#play').tap()
    record('原生触屏播放暂停',state(mp)['paused'] and state(mp)['audioPaused'])
    seek(mp,16.5);snap(mp,'mobile-qte')
    record('手机全画幅及QTE',mp.evaluate('document.documentElement.scrollWidth<=innerWidth') and state(mp)['qteVisible'] and mp.locator('#qte').is_visible())
    nodes=mp.locator('#stage,#film,#uiRoot,#dialogue,#qte,.bar').evaluate_all('xs=>xs.map(x=>{const r=x.getBoundingClientRect(),s=getComputedStyle(x);return {id:x.id||x.className,bounds:{x:r.x,y:r.y,width:r.width,height:r.height},position:s.position,objectFit:s.objectFit,overflow:s.overflow}})')
    mobile.close();b.close()
rec=E/'分层预览_浏览器连续操作.mp4'
r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(raw),'-an','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p',str(rec)],capture_output=True)
record('连续录像转码',r.returncode==0,r.stderr.decode('utf-8','replace'))
r=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(rec),'-f','null','-'],capture_output=True)
record('连续录像完整解码',r.returncode==0)
tested={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in [SRC,O/'时间轴_UI侧.json']}
(E/'交互验收.json').write_text(json.dumps({'checks':checks,'errors':errors,'screenshots':shots,'tested_targets':tested,'recording':str(rec),'recording_capture_kind':'continuous','recording_audio':'no; audio playback asserted from actual audio element state, subjective voice delivery remains user pending','mobile_nodes':nodes},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':len(checks),'recording':str(rec),'screenshots':shots},ensure_ascii=False))
