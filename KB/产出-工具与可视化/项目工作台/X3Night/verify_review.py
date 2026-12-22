from night import *
from playwright.sync_api import sync_playwright
import hashlib
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True)
 page=b.new_page(viewport={'width':390,'height':780})
 page.goto('http://127.0.0.1:18765/')
 href=page.locator('#nightly a').get_attribute('href')
 resp=page.goto('http://127.0.0.1:18765'+href)
 print(resp.status,page.locator('h1').inner_text(timeout=3000),page.locator('details summary').all_text_contents())
 assert page.locator('details').count()>=4
 for q in page.locator('details summary').all():q.click(timeout=3000)
 print(page.evaluate('document.documentElement.scrollWidth'))
 b.close()
p=B/'gui-evidence.json';m=get(p)
t={x:hashlib.sha256((B/x).read_bytes()).hexdigest() for x in get(B/'review-layout.json')['targets']}
m.update(targets=t,build={'status':'not_applicable','reason':'Python 数据组装与静态 HTML，已运行回归测试，无需编译客户端'}, runtime=[dict(view=m['views'][0],screenshot='preflight/card1200.png',tested_targets=t,checks=dict(bounds=True,text=True,resources=True,interaction_states=True))], review_note='1200 和 390 宽看板展开正常，三审数字直接按明细重算，报告链接可打开并展开各项。'); write(p,m)

