"""本机无界面浏览器验证数值报告最终路径和隔离副本。"""
from pathlib import Path
import hashlib,json,shutil
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'正式值_给98_20261109.html'
out=ROOT/'收口_20261109/渲染验证'
out.mkdir(exist_ok=True)
isolated=out/'isolated';isolated.mkdir(exist_ok=True)
copy=isolated/'review.html';shutil.copy2(source,copy)
checks=[];errors=[];external=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=b.new_page(viewport={'width':1440,'height':1100})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
    page.goto(source.as_uri(),wait_until='load')
    checks.append({'name':'final desktop body fits','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.screenshot(path=str(out/'电脑_已定数值.png'))
    page.get_by_role('heading',name='5. 按R级的整期显式路径试算',exact=True).scroll_into_view_if_needed()
    page.screenshot(path=str(out/'电脑_整期路径.png'))
    page.set_viewport_size({'width':390,'height':1000})
    page.evaluate('window.scrollTo(0,0)')
    page.screenshot(path=str(out/'手机_总览.png'))
    checks.append({'name':'mobile body fits with scrollable tables','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.goto(copy.as_uri(),wait_until='load')
    checks.append({'name':'isolated copy same content and tables','passed':page.locator('h1').count()==1 and page.locator('table').count()>=15})
    checks.append({'name':'all image references embedded','passed':page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/"))')})
    checks.append({'name':'no external requests or page errors','passed':not errors and not external})
    b.close()
result={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'checks':checks,'errors':errors,'external':external,'passed':all(x['passed'] for x in checks)}
(out/'渲染结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
