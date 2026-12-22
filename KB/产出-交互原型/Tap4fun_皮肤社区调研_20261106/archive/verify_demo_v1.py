"""Headless checks of the delivered file and an isolated copy; no desktop control."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote
import hashlib
import json
import shutil
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / '皮肤偏好调研_Demo.html'
QA = ROOT / 'qa'
QA.mkdir(exist_ok=True)

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_address[1]}/'
    url = base + quote(PAGE.name)
    results = []
    errors = []
    requests = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width':1440,'height':1080}, device_scale_factor=1, accept_downloads=True, reduced_motion='reduce')
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda request: requests.append(request.url))
        page.goto(url, wait_until='load')
        page.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
        assert page.locator('.sprite img').count()==2
        assert page.locator('.sprite img').evaluate_all('(imgs)=>imgs.every(i=>i.naturalWidth>0 && i.getBoundingClientRect().width>0)')
        assert page.title().startswith('下一套皮肤')
        assert page.locator('input[name=preference]:checked').count() == 0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=str(QA/'desktop.png'), full_page=True)
        results.append('desktop: images loaded; no horizontal overflow; previews do not vote')

        for name in ['冰蓝银辉','原版黑银','月光白银','只换裙装','原版套装','只换头饰']:
            page.get_by_role('button', name=name, exact=True).click()
            assert page.get_by_role('button',name=name,exact=True).get_attribute('aria-pressed') == 'true'
        assert page.locator('input[name=preference]:checked').count() == 0
        page.get_by_role('button', name='冰蓝银辉',exact=True).click()
        page.get_by_role('button', name='只换裙装',exact=True).click()
        page.locator('.comparison').screenshot(path=str(QA/'variants.png'))
        page.get_by_role('button',name='查看四款概念图 ↗').click()
        assert page.locator('dialog').is_visible()
        page.screenshot(path=str(QA/'concept-sheet.png'))
        page.keyboard.press('Escape')
        assert not page.locator('dialog').is_visible()
        results.append('all six preview controls and concept dialog open/escape passed')

        page.get_by_role('button',name='保存我的选择').click()
        assert page.locator('#form-error').is_visible()
        assert page.locator('input[name=preference]').first.evaluate('(e)=>e===document.activeElement')
        page.screenshot(path=str(QA/'validation.png'),full_page=True)
        page.locator('input[name=preference][value=b]').check()
        page.get_by_role('button',name='保存我的选择').click()
        assert '1–2' in page.locator('#form-error').inner_text()
        page.locator('input[name=reason][value=part]').check()
        page.locator('input[name=reason][value=custom]').check()
        assert page.locator('input[name=reason]:disabled').count() == 6
        page.locator('input[name=reason][value=part]').uncheck()
        assert page.locator('input[name=reason]:disabled').count() == 0
        page.locator('input[name=reason][value=part]').check()
        page.locator('#feedback').fill('希望能只换一个简洁的银色头饰。')
        page.get_by_role('button',name='保存我的选择').click()
        assert page.locator('#completion').is_visible()
        assert '部件可换' in page.locator('#summary-preference').inner_text()
        assert '银色头饰' in page.locator('#summary-feedback').inner_text()
        page.screenshot(path=str(QA/'submitted.png'),full_page=True)
        with page.expect_download() as item:
            page.get_by_role('button',name='下载我的回答').click()
        download = item.value
        download.save_as(str(QA/'sample-answer.json'))
        payload=json.loads((QA/'sample-answer.json').read_text(encoding='utf-8'))
        assert payload['demo'] is True and payload['submittedToServer'] is False and payload['preference']=='b'
        results.append('required validation, maximum-two rule, save, accurate summary and JSON download passed')

        page.get_by_role('button',name='修改回答').click()
        assert page.locator('input[name=preference][value=b]').is_checked()
        page.reload(wait_until='load')
        assert page.locator('#restored').is_visible()
        assert page.locator('input[name=preference][value=b]').is_checked()
        page.get_by_role('button',name='保存我的选择').click()
        page.get_by_role('button',name='重新体验',exact=True).click()
        assert page.locator('input[name=preference]:checked').count()==0
        assert page.locator('input[name=reason]:checked').count()==0
        assert page.locator('#feedback').input_value()==''
        assert page.evaluate("localStorage.getItem('tap4fun-skin-survey-demo-v1')") is None
        results.append('edit, reload recovery and reset passed')

        for width in [390,320]:
            page.set_viewport_size({'width':width,'height':844})
            page.evaluate('window.scrollTo(0,0)')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'overflow {width}'
            assert page.locator('.concept').first.bounding_box()['width']<=width
            page.screenshot(path=str(QA/f'mobile-{width}.png'),full_page=True)
        results.append('390px and 320px mobile layouts: no horizontal overflow')
        isolated=QA/'isolated'
        isolated.mkdir(exist_ok=True)
        shutil.copy2(PAGE,isolated/'demo.html')
        page.goto(base+'qa/isolated/demo.html',wait_until='load')
        page.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
        assert page.evaluate("[...document.images].every(i=>i.src.startsWith('data:image/'))")
        assert page.locator('img').count()==7
        page.get_by_role('button',name='冰蓝银辉',exact=True).click()
        assert page.locator('#preview-a .sprite').get_attribute('data-index')=='1'
        assert not [r for r in requests if not r.startswith(base) and not r.startswith('data:')]
        assert not errors, errors
        results.append('isolated single file: all embedded images render, preview works, no external requests or JS errors')
        browser.close()
    server.shutdown()
    source_hash=hashlib.sha256(PAGE.read_bytes()).hexdigest()
    result={'passed':True,'source_sha256':source_hash,'checks':results,'page_errors':errors,'bytes':PAGE.stat().st_size}
    (QA/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
