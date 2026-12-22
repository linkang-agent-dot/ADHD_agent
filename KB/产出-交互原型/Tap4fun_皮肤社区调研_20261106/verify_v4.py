"""Verify coordinated palettes, top swap, game branding and language selection."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import quote
import hashlib
import json
import shutil
from playwright.sync_api import sync_playwright
from survey_locales import LOCALES

ROOT=Path(__file__).resolve().parent
PAGE=ROOT/'皮肤偏好调研_Demo.html'
QA=ROOT/'qa-v5'
QA.mkdir(exist_ok=True)

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def main():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_address[1]}/'
    url=base+quote(PAGE.name)
    checks=[];errors=[];requests=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        ctx=browser.new_context(viewport={'width':1440,'height':1080},locale='zh-CN',accept_downloads=True,reduced_motion='reduce')
        page=ctx.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url))
        page.goto(url,wait_until='load')
        page.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth>0)')
        # The source must keep its aspect ratio inside the selected panel viewport.
        # A stale three-column width distorts a four-column sheet and leaks neighbors.
        assert page.locator('.sprite img').evaluate_all('imgs=>imgs.every(i=>{const r=i.getBoundingClientRect();return Math.abs(r.width/i.naturalWidth-r.height/i.naturalHeight)<0.001})')
        assert page.locator('html').get_attribute('lang')=='zh-CN'
        assert page.locator('html').get_attribute('data-language-source')=='browser'
        assert page.locator('[data-group=b]').count()==2
        assert page.locator('[data-value=head]').count()==0
        assert page.locator('#preview-b .sprite').get_attribute('data-index')=='3'
        assert page.locator('[data-value=skirt]').count()==0
        assert page.locator('.gallery-art .sprite').evaluate_all('els=>els.map(e=>e.dataset.index).join(",")')=='0,1,3'
        assert page.locator('input[name=preference]:checked').count()==0
        assert page.locator('.brand').inner_text()=='Tavern Legend'
        assert 'X3' not in page.locator('body').inner_text()
        assert page.locator('html').get_attribute('data-collector')=='local'
        assert 'Tap4fun' not in page.locator('body').inner_text()
        page.screenshot(path=str(QA/'zh-desktop.png'),full_page=True)
        for group,value in [('a','palette2'),('a','original'),('a','palette1'),('b','original'),('b','top')]:
            el=page.locator(f'[data-group={group}][data-value={value}]');el.click();assert el.get_attribute('aria-pressed')=='true'
        page.locator('[data-group=a][data-value=palette2]').click()
        page.locator('.comparison').screenshot(path=str(QA/'palette.png'))
        page.locator('[data-group=b][data-value=top]').click()
        assert page.locator('#preview-b .sprite').get_attribute('data-index')=='3'
        page.locator('.comparison').screenshot(path=str(QA/'wardrobe.png'))
        page.locator('[data-group=b][data-value=top]').click()
        page.locator('#open-sheet').click();assert page.locator('dialog').is_visible()
        page.screenshot(path=str(QA/'concepts.png'))
        page.keyboard.press('Escape');assert not page.locator('dialog').is_visible()
        checks.append('Only the top can be swapped; gallery shows exactly two palettes and one top, with no skirt option or panel bleed')

        for code,dictionary in LOCALES.items():
            page.locator('#locale').select_option(code)
            assert page.locator('html').get_attribute('lang')==code
            assert page.title()==dictionary['pageTitle']
            visible_copy=page.locator('[data-t]').evaluate_all('els=>els.map(e=>[e.dataset.t,e.textContent])')
            assert all(value==dictionary[key] for key,value in visible_copy)
            assert page.locator('#feedback').get_attribute('placeholder')==dictionary['placeholder']
            assert page.locator('#note-a').inner_text()==dictionary['notePalette2']
            assert page.locator('#note-b').inner_text()==dictionary['noteTop']
            page.locator('[data-group=b][data-value=top]').click()
            assert page.locator('#note-b').inner_text()==dictionary['noteTop']
            page.locator('[data-group=b][data-value=top]').click()
            for width in [1440,390,320]:
                page.set_viewport_size({'width':width,'height':900})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(code,width)
            if code in ['en','de']:
                page.set_viewport_size({'width':390,'height':844});page.evaluate('scrollTo(0,0)')
                page.screenshot(path=str(QA/f'{code}-mobile.png'),full_page=True)
        checks.append('All text keys and dynamic previews in all ten locales; no horizontal overflow at 1440, 390 or 320 pixels')

        page.set_viewport_size({'width':1440,'height':1080});page.locator('#locale').select_option('en')
        page.locator('button[type=submit]').click()
        assert page.locator('#form-error').inner_text()==LOCALES['en']['errorPreference']
        page.locator('#locale').select_option('de')
        assert page.locator('#form-error').inner_text()==LOCALES['de']['errorPreference']
        page.locator('#locale').select_option('en')
        page.screenshot(path=str(QA/'translated-validation.png'),full_page=True)
        page.locator('input[name=preference][value=b]').check()
        page.locator('button[type=submit]').click()
        assert page.locator('#form-error').inner_text()==LOCALES['en']['errorReasons']
        page.locator('input[name=reason][value=part]').check();page.locator('input[name=reason][value=custom]').check()
        assert page.locator('input[name=reason]:disabled').count()==6
        page.locator('input[name=reason][value=part]').uncheck();assert page.locator('input[name=reason]:disabled').count()==0
        page.locator('input[name=reason][value=part]').check()
        page.locator('#feedback').fill('A burgundy top with the original skirt.')
        page.locator('#locale').select_option('fr')
        assert page.locator('input[name=preference][value=b]').is_checked()
        assert page.locator('input[name=reason]:checked').count()==2
        assert page.locator('#feedback').input_value()=='A burgundy top with the original skirt.'
        assert page.locator('#preview-a .sprite').get_attribute('data-index')=='1'
        page.locator('#locale').select_option('en');page.locator('button[type=submit]').click()
        assert page.locator('#completion').is_visible()
        for code,dictionary in LOCALES.items():
            page.locator('#locale').select_option(code)
            assert page.locator('#summary-preference').inner_text()=='B · '+dictionary['bTitle']
            assert dictionary['r_part'] in page.locator('#summary-reasons').inner_text()
        page.locator('#locale').select_option('en')
        page.screenshot(path=str(QA/'translated-summary.png'),full_page=True)
        with page.expect_download() as item:page.locator('#download-answer').click()
        item.value.save_as(str(QA/'sample-answer.json'))
        exported=json.loads((QA/'sample-answer.json').read_text(encoding='utf-8'))
        assert exported['version']==5 and exported['preference']=='b' and exported['exportLanguage']=='en'
        assert exported['preferenceLabel']=='B · '+LOCALES['en']['bTitle'] and exported['submittedToServer'] is False
        page.locator('#edit-answer').click();page.reload(wait_until='load')
        assert page.locator('html').get_attribute('lang')=='en'
        assert page.locator('html').get_attribute('data-language-source')=='saved'
        assert page.locator('#restored').is_visible()
        assert page.locator('input[name=preference][value=b]').is_checked()
        page.locator('button[type=submit]').click();page.locator('#restart').click()
        assert page.locator('input[name=preference]:checked').count()==0
        assert page.locator('input[name=reason]:checked').count()==0
        checks.append('Translated validation, summaries and JSON; language changes preserve answers and previews; reason limits, editing, recovery and reset pass')

        # Fresh player/browser contexts avoid confusing persisted manual choice with auto-detection.
        cases=[('en-US','', 'en','browser'),('es-MX','','es','browser'),('fr-CA','','fr','browser'),('id-ID','','id','browser'),('de-DE','','de','browser'),('ko-KR','','ko','browser'),('zh-HK','','zh-TW','browser'),('ru-RU','','ru','browser'),('uk-UA','','uk','browser'),('ja-JP','','en','fallback'),('en-US','?player_lang=CN','zh-CN','player'),('en-US','?player_lang=ZH','zh-TW','player'),('en-US','?player_lang=KR','ko','player'),('en-US','?player_lang=UA','uk','player'),('en-US','?player_lang=SP','es','player'),('en-US','?lang=zh-Hant','zh-TW','player'),('en-US','?lang=es-MX','es','player')]
        for browser_lang,query,expected,source in cases:
            c=browser.new_context(locale=browser_lang,viewport={'width':390,'height':844});q=c.new_page();q.on('pageerror',lambda e:errors.append(str(e)))
            q.goto(url+query,wait_until='load')
            assert q.locator('html').get_attribute('lang')==expected,(browser_lang,query)
            assert q.locator('html').get_attribute('data-language-source')==source
            c.close()
        page.goto(url+'?player_lang=KR',wait_until='load')
        assert page.locator('html').get_attribute('lang')=='ko' # explicit player language wins over previously saved English
        checks.append('17 automatic-language cases pass: regional browser locales, ten-language matching, CN/ZH/KR/UA/SP game codes, explicit player-language priority and English fallback')

        isolated=QA/'isolated';isolated.mkdir(exist_ok=True);shutil.copy2(PAGE,isolated/'demo.html')
        page.goto(base+'qa-v5/isolated/demo.html?player_lang=EN',wait_until='load')
        page.wait_for_function('[...document.images].every(i=>i.complete&&i.naturalWidth>0)')
        assert page.evaluate("[...document.images].every(i=>i.src.startsWith('data:image/'))")
        assert page.locator('img').count()==10
        assert not [r for r in requests if not r.startswith(base) and not r.startswith('data:')]
        assert not errors,errors
        checks.append('Isolated single-file HTML renders every embedded asset; no external requests or JavaScript errors')
        browser.close()
    server.shutdown()
    result={'passed':True,'source_sha256':hashlib.sha256(PAGE.read_bytes()).hexdigest(),'locales':list(LOCALES),'checks':checks,'page_errors':errors,'bytes':PAGE.stat().st_size}
    (QA/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
