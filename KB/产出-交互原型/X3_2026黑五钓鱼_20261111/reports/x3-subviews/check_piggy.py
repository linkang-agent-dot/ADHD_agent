from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).parent;P=R.parents[1];checks=[];errors=[]
def ck(v,s):
 assert v,s
 checks.append(s);print('PASS',s,flush=True)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.on('pageerror',lambda e:errors.append(str(e)));p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()')
 for i,target in enumerate([60,120,180]):
  p.evaluate('(i)=>{X3UI.pigTier=i;S.piggyProgress=20;S.piggyBuys={};piggy()}',i);p.wait_for_timeout(220);ck(p.locator('[role=progressbar]').get_attribute('aria-valuemax')==str(target),f'tier{i+1} threshold {target}');ck(p.locator('[data-action=buypiggy]').is_disabled(),'not full disabled');p.screenshot(animations="disabled",path=str(R/f'piggy-tier{i+1}-notfull.png'))
  p.evaluate('(n)=>{S.piggyProgress=n;piggy()}',target);ck(p.locator('[data-action=buypiggy]').is_enabled(),'full enabled');p.screenshot(animations="disabled",path=str(R/f'piggy-tier{i+1}-full.png'));before=p.evaluate('S.bait');p.locator('[data-action=buypiggy]').click();ck(p.evaluate('S.bait')-before==[129,323,643][i],'configured bait reward');ck(p.locator('[data-action=buypiggy]').is_disabled(),'bought disabled');p.screenshot(animations="disabled",path=str(R/f'piggy-tier{i+1}-bought.png'));p.evaluate('()=>{X3UI.buyPiggy(X3UI.pigTier)}');ck(p.evaluate('S.bait')-before==[129,323,643][i],'repeat purchase rejected')
 p.evaluate('()=>{S.mockNowMs=Date.now()+86400000;X3UI.ensure();piggy()}');ck(p.evaluate('S.piggyProgress')==0,'purchased progress resets next UTC day');p.evaluate('()=>{S.piggyProgress=40;S.piggyLastBuyDay=null;S.mockNowMs+=86400000;X3UI.ensure();piggy()}');ck(p.evaluate('S.piggyProgress')==40,'unbought progress carries next UTC day');ck(not errors,'no JS errors');b.close()
(R/'piggy-checks.json').write_text(json.dumps({'checks':checks,'errors':errors,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8')
