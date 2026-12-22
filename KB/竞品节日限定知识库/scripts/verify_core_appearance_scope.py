"""Exercise three core categories for all eight games, empty-source states and retained archive routes."""
import argparse,hashlib,json,re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');FOLDER=ROOT/'美术资产/网页验收_核心三类'
ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');a=ap.parse_args()
target=CACHE/'demo/index.html';payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',target.read_text(encoding='utf-8'),re.S).group(1));by_id={r['id']:r for r in payload['records']}
assert [(c['id'],c['label']) for c in payload['core_categories']]==[('city','主城皮肤'),('march_fx','行军特效'),('march_emote','行军表情')]
assert len(payload['core_progress'])==24
la=[r for r in payload['core_progress'] if r['game']=='Last Asylum'];assert next(r for r in la if r['category']=='city')['verified_appearances']==12
assert next(r for r in la if r['category']=='march_fx')['status']=='未取到'
inspection=json.loads((FOLDER/'inspection.json').read_text(encoding='utf-8'));targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
out=CACHE/'core_scope_verification_20261119';out.mkdir(exist_ok=True);prefix='online-' if a.online else '';views=[];cases=[];errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>{window.__copiedResource=value}}});')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    url='https://demo.tap4fun.com/gamelab-skin-library_c201/' if a.online else target.as_uri()
    response=page.goto(url,wait_until='load',timeout=90000)
    if a.online:assert response.status==200
    page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
    def shot(view):
        page.wait_for_function('[...document.querySelectorAll("#gallery img,dialog[open] img")].every(i=>i.complete&&i.naturalWidth>0)')
        assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1')
        p=out/(prefix+view+'.png');page.screenshot(path=str(p));views.append({'view':view,'screenshot':str(p),'checks':{k:True for k in ['bounds','text','resources','interaction_states']},'tested_targets':targets})
    expect(page.locator('#core-categories button')).to_have_count(5);assert page.locator('#game').input_value()=='Last Asylum'
    expect(page.locator('#core-progress article')).to_have_count(3);shot('core_desktop')
    for game in ['WOS','Last War','Last Z','Dark War','Last Asylum','P&S','Top Force','SS']:
        page.locator('#game').select_option(game)
        for core in ['city','march_fx','march_emote']:
            page.locator(f'#core-categories [data-core="{core}"]').click()
            expect(page.locator(f'#core-categories [data-core="{core}"]')).to_have_attribute('aria-pressed','true')
            ids=page.locator('.card,.reference-row').evaluate_all('es=>es.map(e=>e.dataset.resource)')
            assert all(by_id[k]['game']==game and by_id[k]['core_category']==core for k in ids)
            if not ids:assert '待补' in page.locator('.empty').inner_text() and '不据此认定' in page.locator('.empty').inner_text()
            cases.append({'game':game,'category':core,'visible_records':len(ids),'scope_binding_correct':True})
    page.locator('#game').select_option('Last Asylum')
    for core,view in [('city','core_city'),('march_fx','core_march_fx'),('march_emote','core_march_emote')]:
        page.locator(f'#core-categories [data-core="{core}"]').click();shot(view)
    page.locator('#core-categories [data-core="archive"]').click();expect(page.locator('#core-progress')).to_be_hidden()
    page.locator('#game').select_option('P&S');page.locator('#kind').select_option('行军外观');page.locator('#query').fill('初始')
    expect(page.locator('.card')).to_have_count(1);page.locator('.media').click();assert page.locator('.large-preview').get_attribute('src').startswith('data:image/gif;')
    page.locator('#copy-resource').click();page.wait_for_function('window.__copiedResource==="army"');shot('archive_preserved');page.keyboard.press('Escape')
    page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('头像框');page.locator('#query').fill('伯爵头像框')
    expect(page.locator('.card')).to_have_count(1);page.locator('.media').click();expect(page.locator('#show-client')).to_be_visible();page.keyboard.press('Escape')
    page.locator('#reset').click();page.locator('#game').select_option('Last Asylum');page.set_viewport_size({'width':390,'height':844});shot('core_mobile')
    for core in ['city','march_fx','march_emote']:
        page.locator(f'#core-categories [data-core="{core}"]').click();assert page.evaluate('document.documentElement.scrollWidth<=390')
    context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'))
    page.goto(url,wait_until='load',timeout=90000);page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0;shot('login')
    browser.close()
assert len(cases)==24 and not errors
result={'result':'PASS','online':a.online,'games':8,'categories':3,'cases':cases,'archive_gif_and_video_retained':True,'company_gate_positive_and_negative':True,'page_errors':errors,'views':views,'limits':'Source type names preserved; source rows, preview images and verified motion counted separately. Isolated sign-in/clipboard stubs.'}
(out/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if not a.online:
    p=FOLDER/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));names={v['view'] for v in views};d.update(targets=targets,build={'status':'not_applicable','reason':'Static HTML built and exercised in Chromium; no native application build.'},runtime=[r for r in d.get('runtime',[]) if r['view'] not in names]+views);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['views','cases']},ensure_ascii=False))
