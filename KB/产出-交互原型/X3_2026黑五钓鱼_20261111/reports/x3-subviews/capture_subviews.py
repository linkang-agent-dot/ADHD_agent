from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).parent;P=R.parents[1];errors=[];views=[]
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.on('pageerror',lambda e:errors.append(str(e)));p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');p.wait_for_timeout(300);p.screenshot(path=str(R/'after-main.png'))
 for action in ['piggy','world','daily','rod','achievement','baitpacks','basket','select','info','book','record']:
  p.evaluate('(a)=>onAction(a,"")',action);p.wait_for_timeout(350);p.screenshot(path=str(R/f'after-{action}.png'));data=p.evaluate('''()=>({modal,box:(()=>{const e=document.querySelector('.x3Popup');return e?e.getBoundingClientRect().toJSON():null})(),broken:[...document.querySelectorAll('#overlay img')].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.className),text:document.querySelector('#overlayContent').innerText})''');views.append({'view':action,**data});p.evaluate('closeOverlay()')
 p.evaluate("X3UI.rank(true,'reward')");p.wait_for_timeout(300);p.screenshot(path=str(R/'after-rank-rewards.png'));p.evaluate('closeOverlay()');p.evaluate("X3UI.rodBuy('4903086')");p.wait_for_timeout(300);p.screenshot(path=str(R/'after-confirm.png'));b.close()
(R/'subview-capture.json').write_text(json.dumps({'views':views,'errors':errors,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'errors':errors,'views':[{'view':v['view'],'box':v['box'],'broken':v['broken']}for v in views]},ensure_ascii=False))
