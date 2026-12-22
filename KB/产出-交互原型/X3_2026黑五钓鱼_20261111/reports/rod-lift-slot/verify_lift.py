from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,subprocess,hashlib
sys.stdout.reconfigure(encoding='utf-8');R=Path(__file__).parent;P=R.parents[1];V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/rod-lift-slot');V.mkdir(parents=True,exist_ok=True);checks=[];errors=[];runs=[]
def check(ok,msg):
 assert ok,msg
 checks.append(msg);print('PASS',msg,flush=True)
def cast(p,q):
 p.locator(f'[data-action=gmcast][data-id="{q}"]').click();p.wait_for_function('fishingPrototype.getPhase()==="reeling"')
 while p.evaluate('fishingPrototype.getPhase()')=='reeling':
  p.wait_for_function('fishingPrototype.needle()>.44&&fishingPrototype.needle()<.56');p.locator('#reel .hit').dispatch_event('click')
  if p.evaluate('fishingPrototype.getPhase()')=='reeling':p.wait_for_timeout(650)
def boot(b,mode):
 context=b.new_context(viewport={'width':720,'height':1372},record_video_dir=str(V/mode),record_video_size={'width':720,'height':1372});p=context.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
 if mode!='delivery':
  html=(P/'index.html').read_text(encoding='utf-8');code="SLOTS.lift.enabled=true;SLOTS.lift.handoff.measured=true;SLOTS.lift.handoff.fish_center=[565,445];"+("M.lift={...M.reel,approval:'INTERFACE TEST ONLY: existing reel substitute, no lift movie'};" if mode=='substitute' else '')
  assert html.count(';</script><script>')==1
  html=html.replace(';</script><script>',';'+code+'</script><script>');p.route('http://127.0.0.1/lift-interface-test',lambda route:route.fulfill(body=html,content_type='text/html'));p.goto('http://127.0.0.1/lift-interface-test')
 else:p.goto((P/'index.html').as_uri())
 p.wait_for_function("document.body.classList.contains('ready')");return context,p
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 for mode in ['delivery','substitute','missing']:
  c,p=boot(b,mode)
  if mode=='substitute':p.evaluate("()=>{const n=document.createElement('div');n.textContent='接口测试：V7c替身，非拉杆片';n.style.cssText='position:fixed;bottom:0;left:0;z-index:9999;background:#941;color:white;padding:4px';document.body.append(n)}")
  for i in range(2 if mode!='missing' else 1):
   start=p.evaluate('performance.now()');cast(p,4 if i else 1)
   if mode=='delivery':
    check(p.evaluate('fishingPrototype.getPhase()')=='catch','delivery: missing asset keeps existing catch phase');p.screenshot(path=str(R/'after-catch.png'))
   if mode=='substitute':
    p.wait_for_function('fishingPrototype.getPhase()==="lifting"');p.wait_for_timeout(250);check(p.evaluate('document.querySelector("video[data-clip=lift]").loop')==False,'optional lift never loops');p.screenshot(path=str(R/'interface-substitute.png'))
   p.wait_for_function('fishingPrototype.getPhase()==="basket"');p.screenshot(path=str(R/'after-basket.png') if mode=='delivery' else str(R/(mode+'-basket.png')));p.wait_for_function('fishingPrototype.getPhase()==="result"');p.screenshot(path=str(R/'after-reward.png') if mode=='delivery' else str(R/(mode+'-reward.png')))
   phases=[x for x in p.evaluate('fishingPrototype.phaseLog()') if x['t']>=start];motion=p.evaluate('fishingPrototype.motion()');lift=p.evaluate('fishingPrototype.rodLift()');runs.append({'mode':mode,'cast':i+1,'phases':phases,'motion':motion,'lift':lift});check(not motion['errors'],mode+': video switching has no errors');reels=[x for x in motion['switches'] if x['key']=='reel'];check(all(x['startTime']==0 and x['firstMediaTime']<.13 for x in reels),mode+': reel starts from frame zero on consecutive casts')
   if mode=='substitute':
    events=[x for x in lift['events'] if x['t']>=start];started=next(x for x in events if x['event']=='start');ended=next(x for x in events if x['event']=='ended');basket=next(x for x in phases if x['phase']=='basket');check(ended['t']-started['t']>2200,'lift uses actual 2.375s ended, never hardcoded 1.5s');check(-1<=basket['t']-ended['t']<50,'fish arc starts on ended without a disappear/reappear gap');exits=[x for x in motion['switches'] if x['key']=='idle' and x['dissolveMs']==170 and x['t']>=start];check(len(exits)==1 and exits[0]['startTime']==0,'each lift exit records exactly one dissolve to deterministic idle frame zero');check([x['dissolveMs'] for x in motion['switches'] if x['key']=='lift'][-1]==170,'reel to lift uses 170ms dissolve')
   else:
    catch=next(x for x in phases if x['phase']=='catch');basket=next(x for x in phases if x['phase']=='basket');check(450<=basket['t']-catch['t']<850,mode+': missing asset adds no 1.5s fake hold');check('lifting' not in [x['phase'] for x in phases],mode+': no fake lift phase')
   p.locator('[data-action=rewardclose]').click();p.wait_for_function('fishingPrototype.getPhase()==="idle"');check(p.evaluate('document.querySelectorAll("#motionLayer video.active").length')==1,mode+': return cleans obsolete video layers')
  if mode=='substitute':
   p.evaluate('''()=>{window.__resetProbe=null;const obs=new MutationObserver(()=>{const v=document.querySelector('video[data-clip=lift]'),a=v.getAnimations().find(a=>a.playState==='running');if(fishingPrototype.getPhase()==='lifting'&&v.classList.contains('active')&&a){window.__resetProbe={phase:fishingPrototype.getPhase(),animationMs:a.currentTime};obs.disconnect();document.querySelector('#gmBar [data-action=reset]').click()}});obs.observe(document.querySelector('#motionLayer'),{attributes:true,subtree:true,attributeFilter:['class']})}''');cast(p,1);p.wait_for_function('fishingPrototype.getPhase()==="idle"');probe=p.evaluate('window.__resetProbe');check(probe and probe['animationMs']<170,'reset proven inside the live 170ms entrance dissolve');p.wait_for_timeout(3200);check(p.evaluate('fishingPrototype.getPhase()')=='idle' and p.evaluate('fishingPrototype.snapshot().spent')==0,'reset during lift cancels async continuation and grants no reward');check(p.evaluate('document.querySelectorAll("#motionLayer video.active").length')==1,'reset during dissolve leaves exactly one active video')
  raw=p.video.path();c.close()
  if mode=='delivery':
   movie=V/'delivery-missing-lift-two-casts.mp4';subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-c:v','libx264','-crf','21','-preset','fast','-pix_fmt','yuv420p',str(movie)],check=True)
 b.close()
check(not errors,'zero JavaScript errors across delivery and explicitly labelled interface tests')
(R/'results.json').write_text(json.dumps({'checks':checks,'errors':errors,'runs':runs,'video':str(movie),'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest(),'test_boundary':'substitute/missing modes are in-memory HTML only. Actual delivery has disabled empty lift slot; no c6 lift movie exists or is claimed.'},ensure_ascii=False,indent=2),encoding='utf-8')
