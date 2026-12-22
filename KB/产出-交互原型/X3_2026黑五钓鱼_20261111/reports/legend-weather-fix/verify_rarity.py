from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).parent;P=R.parents[1];checks=[];states=[]
def ck(x,msg):
 assert x,msg
 checks.append(msg);print('PASS',msg,flush=True)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 for q,storm,width in [(2,False,720),(3,False,720),(1,True,720),(4,False,375)]:
  c=b.new_context(viewport={'width':width,'height':812 if width==375 else 1280});p=c.new_page();p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.locator(f'[data-action=gmcast][data-id="{q}"]').dispatch_event('click');p.evaluate('(storm)=>{S.storm=storm;persist()}',storm);p.wait_for_function("phase==='reeling'");layout=p.evaluate("()=>{const w=document.querySelector('#weather'),a=w.firstElementChild,r=a.getBoundingClientRect(),c=document.querySelector('#camera').getBoundingClientRect();return{background:getComputedStyle(w).backgroundColor,z:+getComputedStyle(w).zIndex,fishZ:+getComputedStyle(document.querySelector('#catchLayer')).zIndex,x:(r.x-c.x)/c.width,y:(r.y-c.y)/c.height,width:r.width/c.width,height:r.height/c.height,children:[...w.children].map(e=>e.className)}}")
  label=f'q{q}-storm{storm}-{width}'
  ck(layout['background']=='rgba(0, 0, 0, 0)' and layout['z']<layout['fishZ'],label+': transparent atmosphere behind actual fish');ck(layout['children']==['seaAccent'] and layout['x']>.60 and layout['width']<.38 and layout['height']<.25,label+': only a local sea accent, no full-screen rays');p.screenshot(path=str(R/(label+'-reel.png')))
  if q!=4:
   p.evaluate('()=>{reel(false);reel(false);reel(false)}');p.wait_for_function("phase==='idle'");ck(p.evaluate("document.querySelector('#weather').childElementCount===0&&document.querySelector('#weather').className===''"),label+': escape restores clear idle')
  else:
   for i in range(3):
    p.wait_for_function('needle>.44&&needle<.56');p.locator('#reel .hit').dispatch_event('click');p.wait_for_timeout(650 if i<2 else 0)
   p.wait_for_function("phase==='basket'");ck(p.evaluate("document.querySelector('#weather').childElementCount===0"),label+': phone legend fish flight has no covering weather');p.screenshot(path=str(R/'mobile-legend-flight.png'));p.wait_for_function("modal==='reward'");p.wait_for_timeout(350);p.screenshot(path=str(R/'mobile-legend-result.png'));p.locator('[data-action=rewardclose]').click();p.wait_for_function("phase==='idle'");ck(p.locator('#cast').is_enabled(),label+': phone legend result closes to next cast')
  states.append({'label':label,'layout':layout});c.close()
 b.close()
(R/'rarity-results.json').write_text(json.dumps({'checks':checks,'states':states,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
