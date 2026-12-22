from pathlib import Path
import sys,json,threading,functools,http.server,time,hashlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).parents[2];R=Path(__file__).parent
V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v4');V.mkdir(parents=True,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(P)));threading.Thread(target=s.serve_forever,daemon=True).start()
checks=[];shots={};errors=[]
def check(ok,msg):
 assert ok,msg
 checks.append(msg);print('PASS',msg,flush=True)
def act(p,a,id=None):
 q=f'[data-action="{a}"]'+(f'[data-id="{id}"]' if id is not None else '')
 p.locator(q).filter(visible=True).first.click()
def state(p):return p.evaluate('fishingPrototype.snapshot()')
def phase(p,k):p.wait_for_function('(k)=>fishingPrototype.getPhase()===k',arg=k)
def shot(p,k):
 path=R/(k+'.png');p.screenshot(path=str(path));shots[k]=str(path)
def finish(p):
 phase(p,'reeling');act(p,'gmtools')
 for _ in range(3):act(p,'forcehit')
 check(p.locator('#motionLayer video[data-clip="reel"]').evaluate('v=>!v.paused'),'catch and basket retain live reeling motion instead of freezing')
 act(p,'gmtools');phase(p,'result')
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 c=b.new_context(viewport={'width':720,'height':1324},record_video_dir=str(V),record_video_size={'width':720,'height':1324})
 p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f'http://127.0.0.1:{s.server_port}/index.html');p.wait_for_function("document.body.classList.contains('ready')")
 shot(p,'01-main-gm')
 act(p,'previewidle');t=p.evaluate('fishingPrototype.motion().clips.find(v=>v.key==="idle").currentTime');p.wait_for_timeout(1100)
 motion=p.evaluate('fishingPrototype.motion()');check(next(v for v in motion['clips'] if v['key']=='idle')['currentTime']>t+.5,'approved V7 idle video preview advances continuously')
 shot(p,'11-approved-idle-video');act(p,'close')
 check(not motion['errors'],'embedded video decoded and first frame ready')
 rect=p.locator('#viewport').bounding_box();bar=p.locator('#gmBar').bounding_box();check(rect['y']>=bar['height'],'GM reserves top area without covering native HUD')
 for q in range(1,5):
  before=state(p);act(p,'gmcast',q);phase(p,'casting');plan=p.evaluate('fishingPrototype.pendingCatch()')
  check(plan['quality']==q and len(plan['batch'])==1,f'GM tier {q} plans one matching fish before cast')
  check(p.evaluate('fishingPrototype.motion().complete&&document.querySelector("#motionLayer").classList.contains("visible")'),f'tier {q} uses the complete retained video set')
  check(all(x.is_disabled() for x in p.locator('#gmBar [data-action="gmcast"]').all()),f'GM tier {q} prevents overlapping cast')
  phase(p,'bite')
  if q>1:check(p.locator('.rarityWarning').is_visible(),f'tier {q} warning automatically visible')
  p.wait_for_timeout(160);shot(p,f'0{q+1}-tier{q}-bite')
  if q==1:
   phase(p,'reeling');p.wait_for_timeout(4500);shot(p,'12-reel-video');check(p.evaluate('fishingPrototype.motion().clips.find(v=>v.key==="reel").quality.totalVideoFrames')>70,'reel video crosses a full loop with native frame cadence')
  finish(p);r=p.evaluate('fishingPrototype.lastResult()');after=state(p)
  check(p.locator('#weather').inner_html()=='' and p.locator('#weather').get_attribute('class')=='',f'tier {q} reward has no leftover rain or speed lines')
  check(r['batch']==plan['batch'] and r['quality']==q,f'tier {q} settles the same planned batch')
  check(p.locator('.rewardFish').get_attribute('data-fish')==plan['spotlight'],f'tier {q} reward displays actual spotlight fish')
  check(after['shell']==before['shell'] and after['spent']==before['spent']+1,f'GM tier {q} spends one bait and no selection shell')
  shot(p,f'0{q+5}-tier{q}-reward');act(p,'rewardclose');phase(p,'idle')
 act(p,'select');act(p,'choose',31);before=state(p);act(p,'cast');phase(p,'bite')
 check(p.evaluate('fishingPrototype.pendingCatch().quality')==4 and p.locator('.rarityWarning').is_visible(),'normal shell-selected legendary automatically gets legendary presentation')
 finish(p);check(state(p)['shell']==before['shell']-1 and state(p)['selected'] is None,'normal selection consumes exactly one shell at settlement')
 act(p,'rewardclose');phase(p,'idle')
 p.set_viewport_size({'width':390,'height':844});shot(p,'10-mobile-gm')
 check(p.locator('#viewport').bounding_box()['y']>=44,'mobile GM does not cover game')
 check(p.locator('#gmActions').evaluate('e=>[...e.children].every(b=>b.getBoundingClientRect().right<=innerWidth&&b.getBoundingClientRect().bottom<=document.querySelector("#gmBar").getBoundingClientRect().bottom)'),'mobile GM exposes every action without horizontal scrolling')
 act(p,'previewidle');act(p,'gmtools');act(p,'fillatlas');check(p.locator('#motionLayer video[data-clip="idle"]').count()==1 and p.locator('.previewVideo').count()==0,'replacing video preview with atlas restores the retained video node');act(p,'close');act(p,'gmtools')
 act(p,'gmtools');act(p,'unlock');act(p,'gmtools');act(p,'multi');act(p,'multi');act(p,'skip');saved=state(p);act(p,'gmcast',2);finish(p);act(p,'rewardclose');phase(p,'idle');check(all(state(p)[k]==saved[k] for k in ['multi','skip','storm']),'GM restores original multiplier skip and weather settings after cast')
 motion_before_reload=p.evaluate('fishingPrototype.motion()');starts=[v for v in motion_before_reload['switches'] if v['key'] in ['hook','reel']];check(len([v for v in starts if v['key']=='reel'])>=6 and all(v['startTime']<.001 and v['firstMediaTime']<.126 for v in starts),'six consecutive casts rewind hook and reel before playing and present their opening frames')
 act(p,'tab','exchange');act(p,'gmtools');act(p,'fillatlas');act(p,'close');act(p,'gmtools');check(p.locator('#motionLayer video[data-clip="idle"]').evaluate('v=>v.paused'),'closing an overlay on another tab does not restart hidden video');act(p,'tab','main')
 saved=state(p);act(p,'gmcast',2);phase(p,'casting');p.reload();p.wait_for_function("document.body.classList.contains('ready')");check(all(state(p)[k]==saved[k] for k in ['multi','skip','storm']) and 'gmRestore' not in state(p),'reload during GM cast restores persisted player settings')
 saved=state(p);saved['bait']=0;p.evaluate('s=>localStorage.setItem("x3-fishing-runtime-look-v2",JSON.stringify(s))',saved);p.reload();p.wait_for_function("document.body.classList.contains('ready')");before=state(p);act(p,'gmcast',4);p.wait_for_timeout(200);check(p.evaluate('fishingPrototype.getPhase()')=='idle' and state(p)['spent']==before['spent'] and state(p)['bait']==0,'zero-bait GM cannot fabricate bait or progress')
 check(not errors,'no browser JavaScript errors')
 motion=p.evaluate('fishingPrototype.motion()');video=p.video.path();c.close();b.close()
out={'checks':checks,'screenshots':shots,'errors':errors,'motion':motion,'motion_before_reload':motion_before_reload,'continuous_video':str(video),'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()}
(R/'gm-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');s.shutdown()
