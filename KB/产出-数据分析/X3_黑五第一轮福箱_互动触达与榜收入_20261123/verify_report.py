import json,shutil,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent
source=R/'第一轮福箱_互动入口与排行榜.html'
iso=R/'隔离验证';iso.mkdir(exist_ok=True)
copy=iso/'report.html';shutil.copyfile(source,copy)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1280,'height':960},device_scale_factor=1)
    page.goto(source.as_uri(),wait_until='load')
    text=page.locator('body').inner_text()
    for token in ['48,334.97','36,469.88','互动预览','2572','2361']:
        assert token in text,token
    assert page.locator('table').count()==3
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path=str(R/'报告渲染.png'),full_page=True)
    page.goto(copy.as_uri(),wait_until='load')
    assert page.locator('body').inner_text()==text
    assert page.locator('img:not([src^="data:"])').count()==0
    browser.close()
(R/'report_check.json').write_text(json.dumps({'rendered_final_path':str(source),'table_count':3,'numeric_anchors':'PASS','isolated_copy':'PASS','self_contained':'PASS'},ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS final render, isolated copy, numeric anchors, tables')
