"""独立headless Edge验最终路径+隔离单文件；不连接共享浏览器或Unity。"""
import hashlib,json,shutil
from playwright.sync_api import sync_playwright
from research import ROOT,save

source=ROOT/'钓鱼数值摸底报告_单文件_20261105.html'
isolated=ROOT/'evidence/isolated_render';isolated.mkdir(exist_ok=True)
copy=isolated/'report.html';shutil.copy2(source,copy)
screens=ROOT/'evidence/screenshots';screens.mkdir(exist_ok=True)
result={'html_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'screenshots':[],'checks':[]}
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100},device_scale_factor=1)
    errors=[];external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith('file:') else None)
    page.goto(source.as_uri(),wait_until='load')
    for key in ['top','unit-bait','revenue','coin','compare','questions','bait-appendix']:
        if key=='top':page.evaluate('window.scrollTo(0,0)')
        else:page.locator('#'+key).scroll_into_view_if_needed()
        dst=screens/('desktop_'+key+'.png');page.screenshot(path=str(dst))
        result['screenshots'].append(str(dst.relative_to(ROOT)))
    result['checks'].append({'name':'desktop no page overflow','passed':page.evaluate('document.documentElement.scrollWidth <= innerWidth')})
    page.set_viewport_size({'width':390,'height':1000});page.evaluate('window.scrollTo(0,0)')
    page.screenshot(path=str(screens/'mobile_top.png'))
    result['screenshots'].append(str((screens/'mobile_top.png').relative_to(ROOT)))
    result['checks'].append({'name':'mobile exact width / no body overflow','passed':page.evaluate('innerWidth===390 && document.documentElement.scrollWidth<=innerWidth')})
    page.goto(copy.as_uri(),wait_until='load')
    result['checks'].append({'name':'isolated standalone section count','passed':page.locator('section').count()==14})
    result['checks'].append({'name':'isolated standalone charts','passed':page.locator('.chart').count()==3})
    result['checks'].append({'name':'offline no external requests','passed':not external,'requests':external})
    result['checks'].append({'name':'no JS errors','passed':not errors,'errors':errors})
    browser.close()
result['passed']=all(x['passed'] for x in result['checks'])
save(ROOT/'evidence/render_verification.json',result)
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if result['passed'] else 1)
