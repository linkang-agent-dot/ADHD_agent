"""Check the published page and real logged-out redirect without using a user's SSO session."""
import json,re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
target=(CACHE/'deployment_target.txt').read_text().strip()
url='https://demo.tap4fun.com/'+target+'/'

def main():
    results={'url':url}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1000})
        tab=context.new_page()
        response=tab.goto(url,wait_until='domcontentloaded');assert response.status==200
        tab.wait_for_function('!location.pathname.includes("gamelab-skin-library")',timeout=20000)
        tab.wait_for_timeout(1000)
        destination=urlsplit(tab.url)
        results['logged_out_redirect']={'host':destination.hostname,'path':destination.path,'redirected':True}
        # Do not persist transient SSO query parameters or login credentials.
        tab.screenshot(path=str(CACHE/'verification/online-login.png'))
        context.close()
        context=browser.new_context(viewport={'width':1440,'height':1080})
        context.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':True}))
        tab=context.new_page();errors=[];tab.on('pageerror',lambda e:errors.append(str(e)))
        response=tab.goto(url,wait_until='load');assert response.status==200
        tab.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
        assert tab.locator('#total').inner_text()=='1434'
        assert tab.locator('#theme option').count()>10
        tab.locator('#scope-special').click();tab.locator('#game').select_option('SS');tab.locator('#query').fill('星帆工坊')
        tab.locator('.view').click();assert '护盾外观' in tab.locator('dialog').inner_text()
        assert tab.locator('dialog').inner_text().count('集齐 ')==7
        tab.screenshot(path=str(CACHE/'verification/online-specials.png'),full_page=True)
        tab.keyboard.press('Escape');tab.locator('#reset').click();tab.locator('#game').select_option('Top Force');tab.get_by_role('tab',name=re.compile('主城特效')).click()
        tab.locator('#query').fill('爆裂熔岩');tab.locator('.thumb').click()
        tab.wait_for_function('document.querySelector(".large-preview").complete')
        assert tab.locator('.large-preview').evaluate('e=>e.src.startsWith("data:image/gif;")&&e.naturalWidth>0')
        tab.screenshot(path=str(CACHE/'verification/online-effects.png'),full_page=True)
        tab.keyboard.press('Escape');tab.set_viewport_size({'width':390,'height':844})
        assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
        tab.screenshot(path=str(CACHE/'verification/online-mobile.png'),full_page=True)
        assert not errors,errors
        results.update(result='PASS',http=200,records=1434,content_test='Published content with controlled logged-in response; real SSO completion not exercised',page_errors=errors)
        browser.close()
    (CACHE/'online_verification.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(results,ensure_ascii=False))

if __name__=='__main__':main()
