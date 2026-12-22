from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).parent;P=R.parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');p.evaluate('()=>{S.mockNowMs=(S.activityStartDay+7)*86400000;ranking(true)}');p.wait_for_timeout(350);p.screenshot(path=str(R/'rank-ended.png'),animations='disabled');opacity=p.locator('.x3Popup').evaluate('e=>getComputedStyle(e).opacity');assert opacity=='1';b.close()
(R/'ended-evidence-refresh.json').write_text(json.dumps({'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest(),'opacity':opacity,'reason':'Claude P2: refresh only ended-state evidence after popup fade; no production change'},ensure_ascii=False,indent=2),encoding='utf-8')
