from pathlib import Path
import json,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
source=ROOT/'双倍券道具与原礼包标识_v1_单文件.html'
iso=Path('D:/CodexEvidence/coupon-badge-v1-20261109');iso.mkdir(parents=True,exist_ok=True);shutil.copy2(source,iso/'report.html')
out=ROOT/'网页验证';out.mkdir(exist_ok=True);results=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    for name,size,path in [('desktop',dict(width=1360,height=1000),source),('mobile',dict(width=390,height=900),source),('isolated',dict(width=1360,height=1000),iso/'report.html')]:
        page=b.new_page(viewport=size);page.goto(path.as_uri(),wait_until='load')
        page.locator('img').evaluate_all('(xs)=>Promise.all(xs.map(x=>x.decode()))')
        state=page.evaluate('''()=>({overflow:document.documentElement.scrollWidth>innerWidth,images:[...document.images].map(x=>({embedded:x.src.startsWith('data:image/'),loaded:x.complete&&x.naturalWidth>0}))})''')
        assert not state['overflow'] and all(x['embedded'] and x['loaded'] for x in state['images'])
        page.screenshot(path=str(out/f'{name}.png'),full_page=True)
        if name=='desktop':
            page.locator('details').first.locator('summary').click()
            assert page.locator('details').first.get_attribute('open') is not None
        state['name']=name;results.append(state);page.close()
    b.close()
(out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print('PASS desktop/mobile/isolated, all images embedded and decoded')
