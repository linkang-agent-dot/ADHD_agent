"""Read-only capture: current delivery HTML, hidden GM, settled native-size stage."""
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
HTML = Path(r"C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111\index.html")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 720, "height": 1280}, device_scale_factor=1)
    page.goto(HTML.as_uri(), wait_until="load")
    page.evaluate("""async () => {
      await document.fonts.ready;
      document.querySelector('#gmBar')?.remove();
      document.querySelector('#tools')?.remove();
      document.querySelector('#toolsToggle')?.remove();
      const viewport = document.querySelector('#viewport');
      Object.assign(viewport.style,{width:'720px',height:'1280px',left:'0',top:'0',transform:'none'});
      document.querySelector('#stage').style.transform='none';
      X3UI.pigTier=0; S.piggyProgress=0; S.piggyBuys={}; X3UI.piggy();
    }""")
    page.wait_for_timeout(1200)
    page.evaluate("""() => {
      for(const animation of document.getAnimations()) {try {animation.finish()} catch {animation.pause()}}
      document.querySelector('#camera').style.transform='none';
    }""")
    page.locator('#stage').screenshot(path=str(ROOT / 'web-piggy-settled.png'))
    selectors = ['#camera','.x3PiggyPopup','.x3Title','.x3Close','.x3Body','.x3PiggyHero','.x3Progress','.x3Items','.x3Buttons','.x3Fine']
    geometry = page.evaluate("""selectors => selectors.map(selector=>{
      const e=document.querySelector(selector),r=e.getBoundingClientRect(),s=getComputedStyle(e);
      return {selector,text:e.innerText,rect:{x:r.x,y:r.y,w:r.width,h:r.height},opacity:s.opacity,transform:s.transform,font:s.font};
    })""", selectors)
    browser.close()

receipt = {"html": str(HTML), "index_sha256": hashlib.sha256(HTML.read_bytes()).hexdigest(),
           "viewport": [720,1280], "gm_hidden": True, "animations_settled": True,
           "screenshot": str(ROOT / 'web-piggy-settled.png'), "geometry": geometry}
(ROOT / 'web-piggy-settled.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(receipt['index_sha256'])
