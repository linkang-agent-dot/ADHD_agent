"""只读提取现役老虎机数值报告的版式，保存参考截图。"""
from pathlib import Path
import hashlib,json
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
ref=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\接手_20261105\数值配置_v1_1502\数值配置_v1说明.html')
out=root/'收口_20261109/版式参考';out.mkdir(exist_ok=True)
soup=BeautifulSoup(ref.read_text(encoding='utf-8-sig'),'html.parser')
record={'source':str(ref),'sha256':hashlib.sha256(ref.read_bytes()).hexdigest(),'tabs':[b.get_text(' ',strip=True) for b in soup.select('[role=tab]')],
 'adopt':['深蓝页头与金色分隔线','纸色背景与白色内容块','按数值模块分页','先预算/产出，再逐项清单，实施信息放末页'],
 'not_adopt':['旧版业务数值与历史横幅','过小字号','老虎机专用业务字段']}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
 page=b.new_page(viewport={'width':1440,'height':1100});page.goto(ref.as_uri())
 page.locator('header').scroll_into_view_if_needed();page.screenshot(path=str(out/'老虎机_页头与分页.png'))
 page.get_by_role('tab',name='现金与分档',exact=True).click();page.locator('#panel-4').scroll_into_view_if_needed();page.screenshot(path=str(out/'老虎机_现金与分档.png'))
 record['layout']=page.locator('.content').evaluate('(x)=>({width:x.getBoundingClientRect().width,padding:getComputedStyle(x).padding,tabCount:document.querySelectorAll("[role=tab]").length})')
 b.close()
(out/'参考记录.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=False))
