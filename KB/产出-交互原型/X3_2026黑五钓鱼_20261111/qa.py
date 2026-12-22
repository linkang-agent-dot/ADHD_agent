"""Headless browser acceptance for the portable fishing prototype; UI actions drive state."""
from pathlib import Path
import sys, json, threading, functools, http.server, shutil, hashlib, time
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
OUT=ROOT/'qa'; OUT.mkdir(exist_ok=True)
REC=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111'); REC.mkdir(parents=True,exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}/index.html'
checks=[]; shots={}; errors=[]
def check(ok,msg):
    assert ok,msg
    checks.append(msg)
    print('PASS',msg,flush=True)
def shot(page,key):
    page.locator('#toast').wait_for(state='hidden')
    path=OUT/(key+'.png');page.screenshot(path=str(path),full_page=True);shots[key]=str(path)
    page.locator('#phone').screenshot(path=str(OUT/(key+'-phone.png')))
def click(page,selector):page.locator(selector).click()
def state(page):return page.evaluate('fishingPrototype.snapshot()')
def wait_result(page):page.locator('#dialogTitle').filter(has_text='收获满满').wait_for();page.wait_for_function("fishingPrototype.getPhase()==='result'")
def close(page):click(page,'#backdrop [data-action="close"]')
def nav(page,key):click(page,f'#nav [data-action="{key}"]')
try:
  with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    context=browser.new_context(viewport={'width':1390,'height':1000},record_video_dir=str(REC),record_video_size={'width':1390,'height':1000},reduced_motion='reduce')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(URL,wait_until='load');page.wait_for_function('window.fishingPrototype!==undefined')
    check(page.locator('#scene').evaluate('(im)=>im.complete&&im.naturalWidth>0'),'scene asset loaded')
    check(page.evaluate("[...document.images].every(x=>x.complete&&x.naturalWidth>0)"),'all initial images decoded')
    check(state(page)['bait']==29 and state(page)['coin']==0,'initial resources')
    shot(page,'01-main')
    if '--smoke' not in sys.argv:
      before=state(page);click(page,'#cast');check(state(page)['bait']==before['bait']-1,'manual cast consumes exactly one bait')
      check(page.locator('#cast').is_disabled(),'duplicate cast disabled while waiting')
      shot(page,'02-waiting');page.wait_for_function("fishingPrototype.getPhase()==='bite'");click(page,'[data-action="startreel"]');shot(page,'03-reeling')
      click(page,'[data-action="demoreel"]');wait_result(page);check(state(page)['coin']==state(page)['score']>0,'catch grants equal coin and score')
      shot(page,'04-result');close(page)
      nav(page,'atlas');shot(page,'05-atlas');first=next(iter(state(page)['bag']));click(page,f'[data-action="fishdetail"][data-id="{first}"]');b=state(page)['bait'];click(page,f'[data-action="firstreward"][data-id="{first}"]');check(state(page)['bait']==b+3,'first discovery reward grants 3 bait')
      check(page.locator('[data-action="firstreward"]').is_disabled(),'first reward cannot be claimed twice');close(page)
      nav(page,'rod');shot(page,'06-rods');click(page,'[data-action="buyall"]');check(state(page)['rod']==3,'one-click full rod unlock')
      check(page.locator('[data-action="buyall"]').is_disabled(),'one-click full purchase cannot repeat');close(page)
      page.locator('#skip').check();click(page,'#multi');click(page,'#multi');check(state(page)['multi']==10,'rod unlocks x10 batch')
      click(page,'[data-action="addbait"]');click(page,'[data-action="addbait"]')
      b=state(page)['bait'];c=sum(state(page)['bag'].values());click(page,'#cast');wait_result(page)
      check(state(page)['bait']==b-10 and sum(state(page)['bag'].values())==c+10,'skip animation consumes and awards one x10 batch')
      close(page);page.wait_for_timeout(500);check(state(page)['bait']==b-10,'skip mode does not repeat automatically')
      while state(page)['spent']<180:
        click(page,'#cast');wait_result(page);close(page)
      check(state(page)['coin']>=300,'earned enough coins through actual catches')
      nav(page,'exchange');shot(page,'07-exchange');s=state(page);click(page,'[data-action="exchangeitem"][data-id="0"]')
      check(state(page)['coin']==s['coin']-300 and state(page)['cards']==s['cards']+1,'card exchange spends 300 and delivers one card')
      check(state(page)['score']==s['score'],'spending fish coins does not reduce ranking score')
      nav(page,'pass');shot(page,'08-pass');click(page,'[data-action="buypass"][data-id="1"]');b=state(page)['bait'];click(page,'[data-action="passclaim"][data-id="1"]');check(state(page)['bait']==b+5,'advanced pass simulated reward')
      check(page.locator('[data-action="passclaim"][data-id="1"]').is_disabled(),'pass reward cannot be claimed twice')
      nav(page,'supply');shot(page,'09-supply');b=state(page)['bait'];click(page,'[data-action="freebait"]');check(state(page)['bait']==b+20,'free daily supply rewards once');check(page.locator('[data-action="freebait"]').is_disabled(),'free supply disables after claim')
      nav(page,'puzzle')
      for n in range(9):click(page,f'[data-action="puzzlepiece"][data-id="{n}"]')
      shot(page,'10-puzzle');b=state(page)['bait'];click(page,'[data-action="puzzlereward"]');check(state(page)['bait']==b+30,'complete puzzle reward');check(page.locator('[data-action="puzzlereward"]').is_disabled(),'puzzle reward cannot repeat')
      nav(page,'world');shot(page,'11-world');click(page,'#modalbody [data-action="daily"]');shot(page,'12-daily');close(page)
      nav(page,'piggy');shot(page,'13-piggy');b=state(page)['bait'];click(page,'[data-action="buypiggy"][data-id="0"]');check(state(page)['bait']==b+129,'piggy first tier grants 129 bait');check(page.locator('[data-action="buypiggy"][data-id="0"]').is_disabled(),'piggy tier cannot be claimed twice');close(page)
      click(page,'[data-action="achievement"]');shot(page,'14-achievement');c=state(page)['cards'];click(page,'[data-action="buyachievement"][data-id="4"]');check(state(page)['cards']==c+1,'Lv4 achievement pack includes one card');close(page)
      click(page,'[data-action="fillatlas"]');shot(page,'15-atlas-complete');check(page.locator('.fishcard').count()==32,'32 fish entries rendered')
      c=state(page)['cards'];click(page,'[data-action="milestone"][data-id="28"]');check(state(page)['cards']==c+2,'28-species milestone includes two cards');check(page.locator('[data-action="milestone"][data-id="28"]').is_disabled(),'milestone cannot repeat');close(page)
      click(page,'[data-action="selectfish"]');f=page.locator('[data-action="choosefish"]').last.get_attribute('data-id');click(page,f'[data-action="choosefish"][data-id="{f}"]');shell=state(page)['shell'];num=state(page)['bag'][f];click(page,'#cast');wait_result(page);check(state(page)['shell']==shell-1 and state(page)['bag'][f]==num+10,'selected fish consumes one shell and directs one batch');close(page)
      click(page,'[data-action="basket"]');shot(page,'16-basket');close(page)
      saved=state(page);page.reload(wait_until='load');check(state(page)==saved,'local progress survives reload')
      # Boundary fixture is in a separate browser context and never modifies user data.
      edge=browser.new_context(viewport={'width':390,'height':844});ep=edge.new_page();ep.goto(URL);fixture=saved|{'bait':2,'multi':10,'rod':3,'skip':True}
      ep.evaluate('(p)=>localStorage.setItem(p.key,JSON.stringify(p.state))',{'key':'x3-fishing-prototype-20261111-v1','state':fixture});ep.reload();click(ep,'#cast');check(state(ep)['bait']==2 and ep.locator('#page').is_visible(),'insufficient bait opens supply without deduction');edge.close()
      mobile=browser.new_context(viewport={'width':390,'height':844});mp=mobile.new_page();mp.on('pageerror',lambda e:errors.append(str(e)));mp.goto(URL)
      check(mp.evaluate('document.documentElement.scrollWidth<=innerWidth'),'mobile has no horizontal overflow');shot(mp,'17-mobile-main');nav(mp,'atlas');shot(mp,'18-mobile-atlas');close(mp)
      # Standalone copy must render without any companion assets or remote network requests.
      iso=ROOT/'qa-isolated';iso.mkdir(exist_ok=True);shutil.copy2(ROOT/'index.html',iso/'index.html')
      ip=mobile.new_page();remote=[];ip.on('request',lambda req:remote.append(req.url) if not req.url.startswith(('http://127.0.0.1:','data:','blob:')) else None);ip.goto(URL.replace('/index.html','/qa-isolated/index.html'))
      check(ip.evaluate('[...document.images].every(x=>x.complete&&x.naturalWidth>0&&x.src.startsWith("data:image/"))'),'isolated single HTML renders all images from embedded data')
      check(not remote,'no remote network dependencies');mobile.close()
      click(page,'[data-action="reset"]');click(page,'[data-action="confirmreset"]');check(state(page)['bait']==29 and state(page)['rod']==0 and not state(page)['bag'],'reset restores clean initial experience')
      shot(page,'19-final-main');check(not errors,'no browser JavaScript errors')
    vid=page.video.path();context.close();browser.close()
    (OUT/'results.json').write_text(json.dumps({'checks':checks,'screenshots':shots,'errors':errors,'source_sha256':hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest(),'continuous_recording':str(vid)},ensure_ascii=False,indent=2),encoding='utf-8')
    print('RESULT',len(checks),'checks;',len(shots),'screenshots;',vid)
finally:
    server.shutdown()
