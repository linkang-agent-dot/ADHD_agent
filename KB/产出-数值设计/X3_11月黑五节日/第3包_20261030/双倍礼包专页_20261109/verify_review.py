"""Fresh final-path, mobile and isolated single-file review checks."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
source=ROOT/'双倍礼包专区与购买引导_效果图待确认_单文件.html'
iso=Path('D:/CodexEvidence/coupon-hub-review-20261109');iso.mkdir(parents=True,exist_ok=True)
shutil.copy2(source,iso/'report.html')
out=ROOT/'网页验证';out.mkdir(exist_ok=True)
results=dict(source=str(source),sha256=hashlib.sha256(source.read_bytes()).hexdigest(),views=[])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    for name,size,path in [('desktop',dict(width=1440,height=1000),source),('mobile',dict(width=390,height=900),source),('isolated',dict(width=1440,height=1000),iso/'report.html')]:
        page=b.new_page(viewport=size);errors=[];network=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('request',lambda req:network.append(req.url) if req.url.startswith(('http:','https:')) else None)
        page.goto(path.as_uri(),wait_until='load')
        page.locator('img').evaluate_all('(xs)=>Promise.all(xs.map(x=>x.decode()))')
        state=page.evaluate('''()=>({overflow:document.documentElement.scrollWidth>innerWidth,
          images:[...document.images].map(x=>({embedded:x.src.startsWith('data:image/'),loaded:x.complete&&x.naturalWidth>0,
          ratio:x.getClientRects().length===0||Math.abs(x.getBoundingClientRect().width/x.getBoundingClientRect().height-x.naturalWidth/x.naturalHeight)<.02})),
          skuRows:document.querySelectorAll('[data-sku]').length})''')
        assert not state['overflow'] and state['skuRows']==19
        assert len(state['images'])==8 and all(x['embedded'] and x['loaded'] and x['ratio'] for x in state['images'])
        assert not errors and not network
        page.screenshot(path=str(out/f'{name}_full.png'),full_page=True)
        if name=='desktop':
            for i in range(1,4):page.locator(f'#view-{i}').screenshot(path=str(out/f'view_{i}.png'))
            page.locator('#view-1 summary').click()
            assert page.locator('#view-1 details').get_attribute('open') is not None
        state.update(name=name,js_errors=errors,external_requests=network)
        results['views'].append(state);page.close()
    b.close()
(out/'render_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(views=[x['name'] for x in results['views']],images=8,skus=19,sha256=results['sha256']),ensure_ascii=False))
