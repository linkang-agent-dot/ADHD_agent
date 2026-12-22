from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent;p=r.parents[1];checks=[];errors=[]
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);page=b.new_page(viewport={'width':390,'height':844});page.on('pageerror',lambda e:errors.append(str(e)));page.goto((p/'index.html').as_uri());page.wait_for_function("document.body.classList.contains('ready')")
 for spent in [59,60,120,180]:
  page.evaluate('n=>{const s=fishingPrototype.snapshot();s.spent=n;s.purchases=[];localStorage.setItem("x3-fishing-runtime-look-v2",JSON.stringify(s))}',spent);page.reload();page.wait_for_function("document.body.classList.contains('ready')");page.locator('[data-action=piggy]').click();buttons=page.locator('[data-action=buypiggy]');assert [buttons.nth(i).is_disabled() for i in range(3)]==[spent<n for n in [60,120,180]]
  if spent==180:
   before=page.evaluate('fishingPrototype.snapshot().bait');buttons.nth(2).click();assert page.evaluate('fishingPrototype.snapshot().bait')==before+643;assert page.locator('[data-action=buypiggy][data-id="2"]').is_disabled();page.locator('#viewport').screenshot(path=str(r/'mobile-claimed.png'));page.locator('[data-action=close]').click();page.locator('[data-action=piggy]').click();assert page.locator('[data-action=buypiggy][data-id="2"]').is_disabled()
  checks.append(f'progress {spent}: exact tier lock/unlock; 180 reward adds once and claimed state survives reopen');page.locator('[data-action=close]').click()
 page.locator('[data-action=world]').click();assert page.locator('.nativeModal').evaluate('e=>!e.classList.contains("piggyModal")');page.locator('[data-action=close]').click()
 page.locator('[data-action=gmcast][data-id="1"]').click();page.wait_for_function('fishingPrototype.getPhase()==="reeling"')
 while page.evaluate('fishingPrototype.getPhase()')=='reeling':
  page.wait_for_function('fishingPrototype.needle()>.44&&fishingPrototype.needle()<.56');page.locator('#reel .hit').dispatch_event('click');page.wait_for_timeout(650)
 page.wait_for_function('fishingPrototype.getPhase()==="result"');page.locator('[data-action=rewardclose]').click();page.wait_for_function('fishingPrototype.getPhase()==="idle"');page.locator('[data-action=piggy]').click();assert page.locator('.piggyModal').is_visible();checks.append('scoped styles preserve ranking; ordinary cast/reel/flight/reward/450ms-close/return works; piggy reopens after catch');b.close()
assert not errors
f=r/'results.json';result=json.loads(f.read_text(encoding='utf-8'));result['state_checks']=checks;result['state_errors']=errors;result['harness_correction']='Initial harness asserted idle immediately during intentional 450ms reward return; fixed to wait for idle. Production unchanged.';f.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(checks,ensure_ascii=False))
