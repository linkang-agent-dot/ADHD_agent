"""最终交付路径的新鲜渲染；不连接共享浏览器。"""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
src=ROOT/'钓鱼纪念卡与英雄皮肤_单文件审稿.html'
out=ROOT/'验证';out.mkdir(exist_ok=True)
result={'file':str(src),'checks':[],'screenshots':[]}
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100})
    errors=[];external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.goto(src.as_uri(),wait_until='load')
    page.screenshot(path=str(out/'电脑_审稿总览.png'))
    result['screenshots'].append('电脑_审稿总览.png')
    result['checks'].append({'name':'全部8个图片实例完整载入','passed':page.locator('img').count()==8 and page.locator('img').evaluate_all('(imgs)=>imgs.every(x=>x.complete && x.naturalWidth>0)')})
    result['checks'].append({'name':'电脑无横向溢出','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    for name,alt in [('第一卡面','纪念卡第一卡面'),('第二卡面','纪念卡第二卡面')]:
        page.get_by_alt_text(alt,exact=True).scroll_into_view_if_needed()
        page.screenshot(path=str(out/('电脑_'+name+'.png')))
        result['screenshots'].append('电脑_'+name+'.png')
    page.set_viewport_size({'width':390,'height':1000});page.evaluate('scrollTo(0,0)')
    page.screenshot(path=str(out/'手机_审稿总览.png'))
    result['screenshots'].append('手机_审稿总览.png')
    result['checks'].append({'name':'手机无横向溢出','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    result['checks'].append({'name':'离线无外部请求','passed':not external})
    result['checks'].append({'name':'无页面错误','passed':not errors})
    browser.close()
result['passed']=all(x['passed'] for x in result['checks'])
(out/'渲染结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if result['passed'] else 1)
