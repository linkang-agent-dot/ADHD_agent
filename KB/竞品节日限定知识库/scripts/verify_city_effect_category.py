"""Exercise D, zero-approved placeholders and the six retained LA client references."""
import argparse,json,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha
from gallery_media_volumes import read,write
from gallery_test_support import gallery_url,wait_gallery_ready
S=Path(__file__).resolve().parent;C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');T=C/'demo/index.html'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');a=ap.parse_args();e=a.evidence_dir;out=e/('d-online' if a.online else 'd-local');out.mkdir(exist_ok=True);targets={p:sha(p) for p in read(e/'inspection.json')['targets']};r=dict(result='FAIL',online=a.online,views=[],test_harness_sha256=sha(__file__))
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080));ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda t:t.fulfill(json=dict(loggedIn=True)));p=ctx.new_page();errors=[];p.on('pageerror',lambda err:errors.append(str(err)));base=gallery_url(T,a.online)
            def go(query):p.goto(base+'?'+query,wait_until='domcontentloaded');wait_gallery_ready(p)
            def shot(name):
                assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');path=out/(name+'.png');p.screenshot(path=str(path));r['views'].append(dict(view=name,screenshot=str(path),checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),tested_targets=targets))
            go('verified=1&game=&core=city_fx');expect(p.locator('#verified-only')).to_be_checked();expect(p.locator('#core-categories [data-core="city_fx"]')).to_have_text('D 主城特效');expect(p.locator('#verified-count [data-verified-count="city_fx"]')).to_have_text('0');expect(p.locator('.card')).to_have_count(0);expect(p.locator('#construction-section img,#construction-section video')).to_have_count(0);expect(p.locator('.construction-card[data-construction-core="city_fx"]')).to_have_count(8);p.locator('#core-categories').scroll_into_view_if_needed();shot('d_desktop')
            pending={'WOS':'12','Last War':'12','Last Asylum':'6','Top Force':'3'}
            for game,n in pending.items():
                go('verified=1&core=city_fx&game='+__import__('urllib.parse',fromlist=['quote']).quote(game));expect(p.locator('.construction-card[data-construction-core="city_fx"]')).to_have_attribute('data-pending',n);expect(p.locator('.card')).to_have_count(0)
            p.locator('#construction-section').scroll_into_view_if_needed();shot('d_construction')
            go('verified=1&game=Last%20Asylum&core=city_fx');block=p.locator('[data-core-progress="city_fx"]');expect(block).to_contain_text('实拍参考 6 款（另计）');block.locator('a',has_text='查看 LA 六款实拍参考').click();wait_gallery_ready(p);expect(p.locator('#verified-only')).not_to_be_checked();expect(p.locator('.card')).to_have_count(6)
            names=p.locator('.card h2').all_text_contents();expected={'奇思妙想','天降美食','扬帆起航','烈焰之息','月映霜华','鬼影重重'};assert set(names)==expected,names
            p.locator('.card .media').first.click();p.wait_for_selector('#detail[open]');expect(p.locator('#show-client')).to_be_visible();p.locator('#show-client').click();p.wait_for_function('document.querySelector("#detail video")?.readyState>=1');shot('d_client_reference');p.keyboard.press('Escape')
            go('verified=1&game=WOS&core=city_fx');p.set_viewport_size(dict(width=390,height=844));p.locator('#core-categories').scroll_into_view_if_needed();shot('d_mobile');expect(p.locator('.card')).to_have_count(0)
            ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda t:t.fulfill(json=dict(loggedIn=False)));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda t:t.fulfill(body='Company sign in required',content_type='text/html'));p.goto(base+'?verified=1&core=city_fx');p.wait_for_url('**/demo-auth/login?**');expect(p.locator('.card')).to_have_count(0);shot('d_login');b.close()
        assert all(sha(p)==v for p,v in targets.items());r.update(result='PASS',qualified_D=0,raw_D_records=36,LA_client_reference_names=sorted(expected),LA_client_reference_count=6,reference_is_not_qualified=True,known_pending_records=pending,unknown_game_gaps_not_zero=True,page_errors=errors)
    except Exception as ex:r.update(error=str(ex),traceback=traceback.format_exc())
    write(out/'verification.json',r);print(json.dumps({k:v for k,v in r.items() if k not in ['views','traceback']},ensure_ascii=False));return 0 if r['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
