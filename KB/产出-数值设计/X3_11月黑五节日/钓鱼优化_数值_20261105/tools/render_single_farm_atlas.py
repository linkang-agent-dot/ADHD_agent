"""单渔场阶段表：最终路径及隔离文件的最小渲染核验。"""
from pathlib import Path
import json,shutil
from playwright.sync_api import sync_playwright
OUT=Path(__file__).resolve().parents[1]/'单渔场图鉴阶段投放_20261106'
src=OUT/'单渔场图鉴阶段投放_单文件.html'
iso=OUT/'单文件隔离预览.html';shutil.copy2(src,iso)
result={'file':str(src),'checks':[]}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=b.new_page(viewport={'width':1440,'height':1100});errors=[];requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.goto(src.as_uri(),wait_until='load');page.screenshot(path=str(OUT/'阶段表_电脑.png'))
    result['checks'].append({'name':'desktop无横向溢出','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    result['checks'].append({'name':'成本及奖励阶段各12档','passed':page.locator('table').count()==4 and page.locator('table').first.locator('tbody tr').count()==12 and page.locator('table').nth(2).locator('tbody tr').count()==12})
    page.set_viewport_size({'width':390,'height':1000});page.screenshot(path=str(OUT/'阶段表_手机.png'))
    result['checks'].append({'name':'mobile表内横滚不溢出页面','passed':page.evaluate('document.documentElement.scrollWidth<=innerWidth')})
    page.goto(iso.as_uri(),wait_until='load')
    result['checks'].append({'name':'隔离文件仍有完整12档','passed':page.locator('table').first.locator('tbody tr').count()==12})
    result['checks'].append({'name':'无外链及页面错误','passed':not requests and not errors})
    b.close()
result['passed']=all(x['passed'] for x in result['checks'])
(OUT/'渲染结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
