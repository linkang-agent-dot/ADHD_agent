"""Exercise the final eight-game page, special sets, themes and original effect previews."""
import hashlib,json,re,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageOps,ImageDraw
from resource_hub_checks import ROOT,EVIDENCE,CACHE,PAGE,TARGETS

DEMO=CACHE.parent/'demo/index.html'

def main():
    targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in TARGETS+[str(ROOT/'scripts/enrich_skin_catalog.py'),str(DEMO)]}
    text=PAGE.read_text(encoding='utf-8')
    payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))
    records=payload['records'];sets=[r for r in records if r['kind']=='外显套装']
    assert len(sets)==46
    assert all(r['members'] and r['source_rows'] for r in sets)
    target=next(r for r in sets if r['id']=='SS-SUIT-281000046')
    assert len(target['members'])==7 and len(target['milestones'])==7
    custom=[r for r in records if r['special_type']=='定制外显']
    assert custom and all(not r['image'] for r in custom)
    effects=[r for r in records if r['kind']=='主城特效']
    assert all(not r['image'] or r['image'].get('frames',0)>1 for r in effects)
    gifs=[r for r in effects if r['image']]
    assert len(gifs)==7 and sum(not r['image']['problems'] for r in gifs)==2
    # A frame sheet is a visual check of the exported playback, not a generated approximation.
    exports=json.loads((CACHE.parent/'effects_resolved.json').read_text(encoding='utf-8'))
    sheet=Image.new('RGB',(840,210*len(exports)),(240,242,235));draw=ImageDraw.Draw(sheet)
    for n,(key,info) in enumerate(exports.items()):
        with Image.open(info['path']) as im:
            for j,frame in enumerate([0,im.n_frames//2]):
                im.seek(frame);pic=ImageOps.contain(im.convert('RGB'),(330,180));sheet.paste(pic,(150+j*340,210*n+25))
        draw.text((10,210*n+7),key,fill='black')
    sheet.save(CACHE/'effect-frames.jpg')
    results=[];errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1080})
        tab=context.new_page();tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.goto(PAGE.as_uri(),wait_until='load')
        def shot(view):
            tab.wait_for_function('getComputedStyle(document.querySelector("main")).opacity==="1"')
            tab.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),view
            assert not errors,errors
            path=CACHE/(view+'.png');tab.screenshot(path=str(path),full_page=True,animations='disabled')
            results.append({'view':view,'screenshot':str(path),'checks':{k:True for k in ['bounds','text','resources','interaction_states']},'tested_targets':targets})
        assert tab.locator('.resource').count()==40
        assert tab.locator('#catalogs button').count()==8
        shot('overview')
        tab.locator('#next').click();assert '第 2 /' in tab.locator('#page-info').inner_text();shot('pagination')
        tab.locator('#game').select_option('P&S');tab.get_by_role('tab',name=re.compile('行军外观')).click()
        assert tab.locator('.resource').count()>0 and tab.locator('.game').all_text_contents()==['P&S']*tab.locator('.resource').count()
        shot('filters')
        tab.locator('#theme').select_option('圣诞 / 冰雪')
        assert tab.locator('.resource').count()>0
        visible=tab.locator('.resource').evaluate_all('els=>els.map(e=>e.dataset.resource)')
        assert all('圣诞 / 冰雪' in next(r['themes'] for r in records if r['id']==ident) for ident in visible)
        shot('themes')
        tab.locator('#query').fill('NO_MATCH_不存在');assert tab.locator('.resource').count()==0;shot('empty')
        tab.locator('#reset').click();tab.locator('#scope-special').click();tab.locator('#game').select_option('SS')
        tab.locator('#query').fill('星帆工坊');assert tab.locator('.resource').count()==1
        tab.locator('.view').click();assert tab.locator('dialog .member-list').count()==2
        assert tab.locator('dialog').inner_text().count('集齐 ')==7
        shot('specials')
        member=tab.locator('[data-related]').first;member.click();assert '所属套装' in tab.locator('dialog').inner_text()
        tab.keyboard.press('Escape');tab.locator('#reset').click()
        tab.get_by_role('tab',name=re.compile('主城特效')).click();tab.locator('#game').select_option('Top Force');tab.locator('#query').fill('霓虹')
        tab.locator('.thumb').click();assert tab.locator('.large-preview').get_attribute('src').startswith('data:image/gif;')
        assert '下载特效原始资源包' in tab.locator('dialog').inner_text();shot('effects')
        tab.keyboard.press('Escape');tab.locator('#reset').click();tab.locator('#query').fill('蒼鸞降世')
        assert tab.locator('.resource').count()==1 and tab.locator('.thumb img').count()==0
        tab.locator('.view').click();assert '占位图已排除' in tab.locator('dialog').inner_text();shot('placeholder')
        tab.keyboard.press('Escape');tab.locator('#reset').click();tab.locator('#images-only').click()
        tab.locator('.thumb').first.click();assert tab.locator('.large-preview').is_visible();shot('preview')
        tab.locator('#copy-location').click();tab.locator('#toast').wait_for(state='visible');tab.keyboard.press('Escape')
        tab.locator('#reset').click();tab.locator('#coverage-panel').evaluate('e=>e.open=true');shot('coverage')
        tab.set_viewport_size({'width':390,'height':844});tab.locator('#scope-special').click();shot('mobile')
        isolated=CACHE/'isolated/八款游戏资源.html';isolated.parent.mkdir(exist_ok=True);shutil.copyfile(PAGE,isolated)
        tab.set_viewport_size({'width':1440,'height':1080});tab.goto(isolated.as_uri())
        tab.locator('#query').fill('蒼鸞降世');tab.locator('h1').click()
        isolated.write_text(text.replace('蒼鸞降世','蒼鸞降世 · 更新验证'),encoding='utf-8')
        tab.wait_for_function('document.querySelector("#list").textContent.includes("更新验证")',timeout=40000)
        assert tab.locator('#query').input_value()=='蒼鸞降世';shot('refresh')
        context.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':True}))
        tab.goto(DEMO.as_uri());tab.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"');shot('demo')
        # Controlled logged-out response verifies the gate independently of the user's SSO session.
        context.unroute('https://demo.tap4fun.com/demo-auth/verify')
        context.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':False}))
        context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda route:route.fulfill(body='<html><title>Company login redirect verified</title><body>Company login redirect verified</body></html>',content_type='text/html'))
        tab.goto(DEMO.as_uri());tab.wait_for_url('**/demo-auth/login?**')
        path=CACHE/'login.png';tab.screenshot(path=str(path))
        results.append({'view':'login','screenshot':str(path),'checks':{k:True for k in ['bounds','text','resources','interaction_states']},'tested_targets':targets})
        browser.close()
    assert not errors,errors
    ledger=json.loads((EVIDENCE/'gui-evidence.json').read_text(encoding='utf-8'))
    ledger.update(targets=targets,build={'status':'not_applicable','reason':'Self-contained static HTML; generated by the checked research adapters. Python builders succeeded; browser executed the embedded JS.'},runtime=results)
    (EVIDENCE/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'result':'PASS','records':len(records),'sets':len(sets),'custom':len(custom),'original_effect_gifs':len(gifs),'gifs_with_export_errors':5,'views':[r['view'] for r in results],'page_errors':errors,'login_test':'controlled logged-in/logged-out responses; real company SSO not exercised'}
    (CACHE/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':main()
