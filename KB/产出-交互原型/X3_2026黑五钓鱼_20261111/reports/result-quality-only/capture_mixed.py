from pathlib import Path
import hashlib,json
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent;P=R.parents[1];errors=[]
with sync_playwright()as w:
    b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.on('pageerror',lambda e:errors.append(str(e)));p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')&&window.x3Ready")
    p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()')
    p.evaluate('''async()=>{const ids=[1,2,3,4].map(q=>FISH.find(f=>f.quality===q).id);result={batch:[...ids,...ids,ids[0],ids[3]],coins:77,newIds:[],targetBonus:11,quality:4,spotlight:ids[3],oldLevel:1,newLevel:1};$('#stage').dataset.quality=4;setPhase('result');await showReward()}''')
    root=p.locator('.harvestLayer');assert root.get_attribute('data-batch-size')=='10'and root.get_attribute('data-coins')=='77'and root.get_attribute('data-new')=='false'and root.get_attribute('data-quality')=='4'
    p.screenshot(path=str(R/'mixed-ten.png'),animations='disabled');b.close()
assert not errors,errors
(R/'mixed-ten.json').write_text(json.dumps({'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest(),'batch':10,'coins':77,'target':11,'first':False,'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8');print('Fresh mixed ten, non-first result and retained values verified')
