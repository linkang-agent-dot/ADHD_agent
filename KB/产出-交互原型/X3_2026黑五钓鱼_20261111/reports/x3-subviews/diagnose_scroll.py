from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).parent;P=R.parents[1];rows=[]
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()')
 def snap(name):
  rows.append({'step':name,'nodes':p.evaluate("['#viewport','#stage','#overlayContent','.x3Popup','.x3Body'].map(s=>{const e=document.querySelector(s);return e?{path:s,rect:e.getBoundingClientRect().toJSON(),scrollLeft:e.scrollLeft,scrollTop:e.scrollTop,scrollWidth:e.scrollWidth,clientWidth:e.clientWidth,overflow:getComputedStyle(e).overflow}:null})")})
 p.evaluate('rods()');p.wait_for_timeout(250);snap('rod-open');p.locator('[data-action=x3rod]').first.click();p.wait_for_timeout(250);snap('confirm-open');p.locator('#overlay [data-action=rod]').click();p.wait_for_timeout(250);snap('cancel');p.evaluate("X3UI.rank(true,'reward')");p.wait_for_timeout(250);p.locator('[data-action=x3item]').first.click();p.wait_for_timeout(250);snap('itemtips');b.close()
(R/'scroll-diagnosis.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
