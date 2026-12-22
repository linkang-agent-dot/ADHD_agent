import hashlib
import json
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).parent;source=root/'续册开发方案_20261120.html'
dest=Path(r'D:\X3Export\cardbook-prestige-20261120\plan-isolated-final');dest.mkdir(exist_ok=True)
target=dest/'续册开发方案_20261120.html';shutil.copyfile(source,target)
assert hashlib.sha256(source.read_bytes()).digest()==hashlib.sha256(target.read_bytes()).digest()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True);page=browser.new_page(viewport={'width':1200,'height':1000})
    page.goto(target.as_uri());assert page.locator('table').count()==3
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.locator('img').evaluate_all('(nodes)=>nodes.every(n=>n.src.startsWith("data:image/"))')
    assert page.locator('link[rel="stylesheet"],script[src]').count()==0
    page.screenshot(path=str(dest/'isolated-render.png'),full_page=True);browser.close()
receipt={'single_file_copy_sha_exact':True,'isolated_headless_render':True,'tables':3,'horizontal_overflow':False,'all_images_embedded':True,'path':str(source),'isolated_screenshot':str(dest/'isolated-render.png')}
(root/'续册开发_20261120/方案HTML验收_20261120.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
