from pathlib import Path
import sys,threading,functools,http.server,json,hashlib,time,shutil
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
R=Path('C:\\ADHD_agent\\KB\\产出-交互原型\\X3_2026黑五钓鱼_20261111\\revision-v2');P=R.parent;Q=Path('C:\\ADHD_agent\\KB\\产出-交互原型\\X3_2026黑五钓鱼_20261111\\reports\\fidelity-v4\\regression');Q.mkdir(exist_ok=True)
V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v4/regression');V.mkdir(parents=True,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(P)))
threading.Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}/index.html'
results=[];shots={};errors=[]
def check(ok,t):
 assert ok,t
 results.append(t);print('PASS',t,flush=True)
def state(p):return p.evaluate('fishingPrototype.snapshot()')
def action(p,key,id=None):
 sel=f'[data-action="{key}"]'+('' if id is None else f'[data-id="{id}"]')
 root=p.locator('#overlay')
 target=root.locator(sel) if root.is_visible() and root.locator(sel).count() else p.locator(sel)
 target.filter(visible=True).first.click()
def shot(p,key):
 p.locator('#toast').wait_for(state='hidden')
 p.wait_for_function('[...document.images].filter(i=>i.src).every(i=>i.src.startsWith("data:image/")&&i.complete&&i.naturalWidth>0)')
 p.locator('#viewport').screenshot(path=str(Q/(key+'.png')))
 shots[key]=str(Q/(key+'.png'))
def tools(p):
 if p.locator('#tools').is_hidden():p.locator('#gmBar [data-action=gmtools]').click()
def close_tools(p):
 if p.locator('#tools').is_visible():p.locator('#closeTools').click()
try:
 with sync_playwright() as w:
  b=w.chromium.launch(channel='chrome',headless=True);c=b.new_context(viewport={'width':1100,'height':1000},record_video_dir=str(V),record_video_size={'width':1100,'height':1000})
  p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url,wait_until='load');p.wait_for_function("document.body.classList.contains('ready')");p.wait_for_function('window.fishingPrototype!==undefined')
  check(not errors,'native v2 JavaScript loaded without errors')
  check(p.evaluate('[...document.images].filter(i=>i.src).every(i=>i.complete&&i.naturalWidth>0)'),'native images decoded')
  shot(p,'01-main')
  action(p,'rod');shot(p,'02-rod');action(p,'close')
  individual=b.new_context(viewport={'width':1100,'height':1000});rp=individual.new_page();rp.goto(url,wait_until='load');rp.wait_for_function("document.body.classList.contains('ready')");p.wait_for_function("document.body.classList.contains('ready')");action(rp,'rod');action(rp,'buyrod',1)
  check(state(rp)['rod']==1,'first individual rod purchase unlocks its tier');shot(rp,'02b-rod-step1');action(rp,'buyall');check(state(rp)['rod']==1,'full purchase cannot repeat after individual purchase')
  action(rp,'buyrod',2);check(state(rp)['rod']==2,'second individual rod purchase unlocks next tier');shot(rp,'02c-rod-step2');action(rp,'buyrod',3);check(state(rp)['rod']==3,'third individual rod purchase unlocks skip');individual.close()
  action(p,'book');shot(p,'03-book');action(p,'bookselect',1);shot(p,'04-book-selected');action(p,'close')
  if '--smoke' not in sys.argv:
   before=state(p);action(p,'cast');p.wait_for_function("fishingPrototype.getPhase()==='casting'");shot(p,'05-cast')
   p.wait_for_function("fishingPrototype.getPhase()==='reeling'");shot(p,'06-reeling')
   check(state(p)['bait']==before['bait']-1,'one cast consumes exactly one bait')
   check(p.locator('#mainControls').evaluate("e=>getComputedStyle(e).visibility==='hidden'"),'main controls collapse while fishing')
   tools(p);action(p,'forcemiss');close_tools(p);check(p.evaluate('fishingPrototype.misses()')==1,'reel miss feedback does not consume extra bait')
   for i in range(3):
    p.wait_for_function('fishingPrototype.needle()>.42&&fishingPrototype.needle()<.55')
    p.locator('#reel .hit').click(force=True)
    if p.evaluate('fishingPrototype.progress()')>=100:break
   if p.evaluate('fishingPrototype.getPhase()')=='reeling':
    tools(p)
    while p.evaluate('fishingPrototype.getPhase()')=='reeling':action(p,'forcehit')
    close_tools(p)
   p.wait_for_function("fishingPrototype.getPhase()==='result'");shot(p,'07-reward')
   check(p.locator('.rewardFish').get_attribute('data-fish')==p.evaluate('fishingPrototype.lastResult().batch[0]'),'reward card uses the actual caught fish')
   check(state(p)['score']-before['score']==state(p)['coin']-before['coin']>0,'catch grants coin and score together')
   flow=p.evaluate('fishingPrototype.phaseLog()');check(all(x in [r['phase'] for r in flow] for x in ['casting','waiting','bite','reeling','catch','basket','result']),'ordinary cast contains every distinct stage')
   action(p,'rewardclose');p.wait_for_function("fishingPrototype.getPhase()==='idle'")
   action(p,'rod');action(p,'buyall');check(state(p)['rod']==3,'native full-purchase unlocks master rod');shot(p,'08-rod-owned');action(p,'close')
   action(p,'multi');action(p,'multi');check(state(p)['multi']==10,'master rod exposes x10')
   action(p,'skip');n=state(p)['spent'];action(p,'cast');p.wait_for_function("fishingPrototype.getPhase()==='result'");check(state(p)['spent']==n+10,'skip consumes only one x10 batch')
   check(state(p)['targetReward'] and len(state(p)['targetHits'])==3,'actual batch IDs complete the three target fish once')
   shot(p,'09-skip-reward');action(p,'rewardclose');p.wait_for_function("fishingPrototype.getPhase()==='idle'");saved_batch=state(p);shot(p,'09b-targets-complete');p.wait_for_timeout(400);check(state(p)==saved_batch,'skip does not automatically repeat or grant target bonus twice')
   for key in ['exchange','pass','supply','puzzle']:
    action(p,'tab',key);shot(p,'10-'+key)
   action(p,'tab','supply');action(p,'supply',0);n=state(p)['bait'];check(p.locator('[data-action="supply"][data-id="0"]').is_disabled(),'free supply cannot repeat')
   action(p,'tab','main');action(p,'book');action(p,'first');n1=state(p)['bait'];action(p,'first');check(state(p)['bait']==n1,'first discovery reward is idempotent');shot(p,'11-book-claim');action(p,'close')
   action(p,'world');shot(p,'12-world');action(p,'daily');shot(p,'13-daily');action(p,'close')
   action(p,'achievement');shot(p,'14-achievement');action(p,'close');action(p,'basket');shot(p,'15-basket');action(p,'close');action(p,'piggy');shot(p,'16-piggy');action(p,'close')
   # Noncontiguous discovery: actual species identity, rather than total count.
   action(p,'select');action(p,'choose',31);action(p,'cast');p.wait_for_function("fishingPrototype.getPhase()==='result'");action(p,'rewardclose');p.wait_for_function("fishingPrototype.getPhase()==='idle'")
   check(state(p)['targetRound']==1,'completed collection advances on the next cast')
   action(p,'book')
   for _ in range(3):action(p,'booknext')
   last=p.evaluate('fishingPrototype.fish[31].id');unknown=p.evaluate('fishingPrototype.fish.findIndex((f,i)=>i>=24&&!fishingPrototype.snapshot().bag[f.id])')
   check(p.locator(f'.bookFishCell[data-fish="{last}"]').get_attribute('data-state')=='new','noncontiguous last fish appears as discovered')
   action(p,'bookselect',31);selected=p.evaluate('fishingPrototype.selectedFish()')
   if unknown>=0:
    unknown_id=p.evaluate(f'fishingPrototype.fish[{unknown}].id')
    check(p.locator(f'.bookFishCell[data-fish="{unknown_id}"]').get_attribute('data-state')=='unknown','undiscovered neighbor stays unknown')
    action(p,'bookselect',unknown);check(p.evaluate('fishingPrototype.selectedFish()')==selected,'unknown fish cannot replace selected discovered fish')
   shot(p,'16b-book-noncontiguous');action(p,'close')
   # Earn currency through the same native one-batch path, then verify delivery.
   while state(p)['coin']<100:
    tools(p);action(p,'addbait');close_tools(p);action(p,'cast');p.wait_for_function("fishingPrototype.getPhase()==='result'");action(p,'rewardclose');p.wait_for_function("fishingPrototype.getPhase()==='idle'")
   before_exchange=state(p);action(p,'tab','exchange');action(p,'exchange',1)
   check(state(p)['tokens']==before_exchange['tokens']+1 and state(p)['coin']==before_exchange['coin']-100 and state(p)['score']==before_exchange['score'],'token exchange delivers item and preserves cumulative score')
   action(p,'tab','main');p.locator('#mainHotspots [aria-label="补充鱼饵"]').click();check(p.evaluate('fishingPrototype.getTab()')=='supply','native bait plus opens daily supply');action(p,'tab','main')
   saved=state(p);p.reload(wait_until='load');p.wait_for_function("document.body.classList.contains('ready')");check(state(p)==saved,'native experience persists after reload')
   action(p,'skip');tools(p);action(p,'storm');action(p,'addbait');close_tools(p);action(p,'cast');p.wait_for_function("fishingPrototype.getPhase()==='bite'");shot(p,'17-storm-warning');p.wait_for_function("fishingPrototype.getPhase()==='reeling'");shot(p,'18-storm-reel');tools(p);action(p,'escape');close_tools(p);p.wait_for_function("fishingPrototype.getPhase()==='idle'");check(p.locator('#reel').is_hidden(),'escape returns to idle and hides reel')
   mobile=b.new_context(viewport={'width':390,'height':844});mp=mobile.new_page();mp.goto(url,wait_until='load');mp.wait_for_function("document.body.classList.contains('ready')");p.wait_for_function("document.body.classList.contains('ready')");shot(mp,'19-mobile-main');action(mp,'book');shot(mp,'20-mobile-book');check(mp.evaluate('document.documentElement.scrollWidth<=innerWidth'),'mobile has no horizontal overflow');mobile.close()
   # Standalone copy, same bytes, no companion images/scripts.
   isolated=Path('C:\\ADHD_agent\\KB\\产出-交互原型\\X3_2026黑五钓鱼_20261111\\reports\\fidelity-v4\\isolated');isolated.mkdir(exist_ok=True);shutil.copy2(P/'index.html',isolated/'index.html');ip=c.new_page();remote=[];ip.on('request',lambda r:remote.append(r.url) if not r.url.startswith(('http://127.0.0.1:','data:','blob:')) else None);ip.goto(url.replace('/index.html','/reports/fidelity-v4/isolated/index.html'));ip.wait_for_function("document.body.classList.contains('ready')");check(ip.evaluate('[...document.images].filter(i=>i.src).every(i=>i.src.startsWith("data:image/")&&i.complete&&i.naturalWidth>0)'),'isolated single HTML decodes native resources');check(not remote,'no CDN or remote dependencies');ip.close()
   tools(p);action(p,'reset');close_tools(p);shot(p,'21-final-main');check(not errors,'zero JavaScript errors through native interactions')
  video=p.video.path();c.close();b.close()
  out={'checks':results,'errors':errors,'screenshots':shots,'video':str(video),'sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()}
  (Q/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('RESULT',len(results),'checks;',len(shots),'views;',video,flush=True)
finally:s.shutdown()
