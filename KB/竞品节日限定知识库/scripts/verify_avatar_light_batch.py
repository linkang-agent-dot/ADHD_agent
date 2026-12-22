"""One online static-image batch check; no per-frame video or GUI completion runs."""
import base64,hashlib,json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent.parent
CASE=ROOT/'美术资产/LA_真机展示/原客户端续取证'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
batch=json.loads((CASE/'头像框轻量批_20261119.json').read_text(encoding='utf-8'))
out=CACHE/'avatar_light_verification_20261119';out.mkdir(exist_ok=True)
target=CACHE/'demo/index.html';checks=[];errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080})
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    response=page.goto('https://demo.tap4fun.com/gamelab-skin-library_c201/',wait_until='load',timeout=90000);assert response.status==200
    page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
    page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('头像框');page.locator('#theme').select_option('');page.locator('#query').fill('')
    expect(page.locator('.card')).to_have_count(batch['available'])
    for r in batch['rows']:
        if not r['image']:continue
        page.locator('#query').fill(r['name']);expect(page.locator('.card[data-resource="'+r['id']+'"]')).to_be_visible()
        page.locator('.media').click();assert page.locator('#detail-title').inner_text()==r['name']
        uri=page.locator('.large-preview').get_attribute('src');assert uri.startswith('data:image/png;')
        assert hashlib.sha256(base64.b64decode(uri.split(',',1)[1])).hexdigest()==r['image_sha256']
        page.locator('dialog details summary').click()
        assert r['model'] in page.locator('dialog details').inner_text()
        checks.append({'id':r['id'],'name':r['name'],'normal_preview_png_matches':True,'source_model_present':True})
        page.keyboard.press('Escape')
    page.locator('#query').fill('');page.wait_for_function('Array.from(document.querySelectorAll("#gallery img")).every(i=>i.complete&&i.naturalWidth>0)')
    page.screenshot(path=str(out/'avatar_batch.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.locator('#query').fill('公爵头像框');page.locator('.media').click()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    expect(page.locator('.large-preview')).to_be_visible();page.screenshot(path=str(out/'mobile_avatar_batch.png'),full_page=True)
    assert not errors;browser.close()
result={'at':datetime.now().astimezone().isoformat(),'result':'PASS','scope':'One online static-image batch; only seven available previews checked. Missing five remain gaps. No new per-frame video or per-frame GUI acceptance. Positive login response isolated for this render check; no real SSO identity claim.','available_verified':len(checks),'missing':batch['missing'],'checks':checks,'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'page_errors':errors,'screenshots':[str(out/'avatar_batch.png'),str(out/'mobile_avatar_batch.png')]}
(out/'online-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['checks','screenshots']},ensure_ascii=False))
