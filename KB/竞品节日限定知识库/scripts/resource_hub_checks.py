"""Inspect and verify the resource HTML using the existing offline review pattern."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT/'美术资产/网页验收_八款全量'
CACHE = Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\verification')
ENTRY = ROOT/'美术资产/资源与下载入口.html'
PAGE = CACHE.parent/'八款游戏_皮肤资源.html'
TARGETS = [str(p) for p in [PAGE,ENTRY,ROOT/'scripts/resource_hub.html.template',
           ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/build_skin_download_index.py',
           ROOT/'scripts/build_art_inventory.py',ROOT/'scripts/build_eight_skin_catalog.py']]


def inspect():
    reference = ENTRY
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        tab = browser.new_page(viewport={'width':1440,'height':1000})
        tab.goto(reference.as_uri())
        observed = tab.locator('main').evaluate('e=>({width:e.getBoundingClientRect().width,maxWidth:getComputedStyle(e).maxWidth,font:getComputedStyle(e).fontSize,lineHeight:getComputedStyle(e).lineHeight,overflow:document.documentElement.scrollWidth>innerWidth})')
        observed['row'] = tab.locator('.resource').first.evaluate('e=>({grid:getComputedStyle(e).gridTemplateColumns,children:e.children.length,images:e.querySelectorAll("img").length})')
        browser.close()
    data = {'references':[str(reference),str(ROOT/'美术资产/资产索引.json')], 'targets':TARGETS,
            'nodes':[{'path':'existing offline review: html/body/main','parent_chain':['html','body'],
                      'layout_owner':'existing review main + body CSS','layout':observed,
                      'binding_review':'Existing list has 18 resources and contained thumbnails. New complete registry has 1388 rows across eight games; add pagination and coverage, preserve current image modal and source attribution.'},
                     {'path':'planned resource hub: main / toolbar / resource list','parent_chain':['html','body','main'],
                      'layout_owner':'Existing responsive grid, name-cell thumbnail and native dialog; eight game cards use a 4/2-column grid, list renders 40 records per page',
                      'layout':{'planned_max_width':1320,'planned_body_font':16,'planned_detail_min_font':14,'mobile':'stack rows below 760px'},
                      'binding_review':'Source: 美术资产/八款游戏皮肤索引.json. Full self-contained HTML goes to D drive, original C entry routes to it. Status derives separately from model match and image availability; records may be default/upgrade forms, not distinct cash SKUs.'}]}
    path = EVIDENCE/'inspection.json'
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest = EVIDENCE/'gui-evidence.json'
    ledger = json.loads(manifest.read_text(encoding='utf-8'))
    ledger['inspection']=str(path)
    if 'preview' not in ledger['views']:ledger['views'].append('preview')
    manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'inspection':str(path),'existing_layout':observed},ensure_ascii=False))


def verify():
    # Exercise the actual research -> Markdown -> HTML regeneration path once.
    before = PAGE.stat().st_mtime_ns
    rebuilt = subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/build_art_inventory.py')],capture_output=True,encoding='utf-8',errors='replace')
    assert rebuilt.returncode==0,rebuilt.stderr
    assert PAGE.stat().st_mtime_ns>before
    (CACHE/'build.log').write_text(rebuilt.stdout,encoding='utf-8')
    targets = {p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in TARGETS}
    results=[]
    details={}
    text=PAGE.read_text(encoding='utf-8')
    assert '<script src=' not in text and 'url(http' not in text and '<link ' not in text
    payload=json.loads(re.search(r'<script type="application/json" id="resource-data">(.*?)</script>',text,re.S).group(1))
    image_rows=[r for r in payload['records'] if r['image']]
    assert len([r for r in image_rows if r['kind']!='节日活动美术'])==10
    assert all(r['image']['data_uri'].startswith('data:image/') for r in image_rows)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        tab=browser.new_page(viewport={'width':1440,'height':1080},device_scale_factor=1)
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.goto(PAGE.as_uri(),wait_until='load')
        assert tab.locator('.resource').count()==18
        assert tab.locator('#total').inner_text()=='18'
        assert tab.locator('#skin-count').inner_text()=='11'
        assert len(tab.locator('#catalogs article').all())==3

        def shot(view):
            tab.wait_for_function('getComputedStyle(document.querySelector("main")).opacity==="1"')
            tab.wait_for_function('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
            assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),view
            assert tab.locator('img').evaluate_all('imgs=>imgs.every(i=>i.src.startsWith("data:image/")&&getComputedStyle(i).objectFit==="contain")')
            assert not errors,errors
            path=CACHE/(view+'.png')
            tab.screenshot(path=str(path),full_page=True,animations='disabled')
            results.append({'view':view,'screenshot':str(path),'checks':{k:True for k in ['bounds','text','resources','interaction_states']},'tested_targets':targets})

        shot('overview')
        assert tab.locator('.thumb img').count()==len(image_rows)
        tab.locator('[data-resource="WOS-SKIN-6000080"] .thumb').click()
        assert tab.locator('dialog .large-preview').is_visible()
        assert tab.locator('dialog .large-preview').evaluate('i=>i.naturalWidth')==580
        assert tab.locator('dialog a',has_text='图片出处').get_attribute('href')=='https://altema.jp/whiteoutsurvival/toshinosousyoku'
        shot('preview')
        tab.keyboard.press('Escape')
        tab.get_by_role('tab',name='主城外观').click()
        assert tab.locator('.resource').count()==6
        tab.locator('#game').select_option('P&S')
        assert tab.locator('.resource').count()==1
        assert tab.locator('.resource h3').inner_text()=='灵蛇启运'
        tab.locator('#status').select_option('模型入口待定位')
        assert tab.locator('.resource').count()==1
        shot('filters')
        tab.locator('#query').fill('不存在的资源_NO_MATCH')
        assert tab.locator('.resource').count()==0
        assert tab.get_by_text('没有符合条件的资源').is_visible()
        shot('empty')
        tab.locator('#reset').click()
        assert tab.locator('.resource').count()==18
        tab.locator('[data-resource="WOS-SKIN-6000530"] .view').click()
        assert tab.locator('dialog').is_visible()
        assert 'castle_dress_58' in tab.locator('dialog').inner_text()
        tab.locator('#copy-location').click()
        tab.locator('#toast').wait_for(state='visible',timeout=5000)
        tab.keyboard.press('Escape')
        assert not tab.locator('dialog').is_visible()
        details['interaction']='kind/game/status/search/empty/reset/detail/copy/Escape passed'
        tab.set_viewport_size({'width':390,'height':844})
        shot('mobile')
        tab.locator('[data-resource="WOS-SKIN-6000530"] .view').click()
        box=tab.locator('dialog').bounding_box()
        assert box['x']>=0 and box['x']+box['width']<=390
        tab.locator('#close').click()

        # Standalone copy needs no service. Change only that copy, then wait for
        # its real 30-second reload and verify updated content + retained filters.
        isolated=CACHE/'isolated/资源与下载入口.html'
        isolated.parent.mkdir(exist_ok=True)
        shutil.copyfile(PAGE,isolated)
        tab.set_viewport_size({'width':1440,'height':1080})
        tab.goto(isolated.as_uri(),wait_until='load')
        tab.locator('#query').fill('守望')
        tab.locator('#game').select_option('WOS')
        tab.locator('h1').click()
        assert tab.locator('.resource').count()==1
        tab.locator('#refresh').click()
        tab.wait_for_load_state('load')
        assert tab.locator('#query').input_value()=='守望'
        assert tab.locator('#game').input_value()=='WOS'
        revised=text.replace('守望春日','守望春日 · 更新验证')
        isolated.write_text(revised,encoding='utf-8')
        tab.wait_for_function('document.querySelector("#list").textContent.includes("更新验证")',timeout=40000)
        assert tab.locator('#query').input_value()=='守望'
        assert tab.locator('.resource').count()==1
        shot('refresh')
        details['refresh']='research builder rebuilt final HTML; independent file loaded; manual/real 30-second automatic reload retained filters and displayed changed data'
        details['page_errors']=errors
        details['images']={'inline_images':len(image_rows),'skins_with_images':10,'missing_skin':'P&S圣诞鹿车','enlarge_and_attribution':'passed','isolated_copy':'all images decoded without external files'}
        browser.close()
    manifest=EVIDENCE/'gui-evidence.json'
    ledger=json.loads(manifest.read_text(encoding='utf-8'))
    ledger.update(targets=targets,build={'status':'pass','path':str(CACHE/'build.log'),'exit_code':0},runtime=results)
    manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
    (CACHE/'verification.json').write_text(json.dumps(details,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'result':'PASS','views':[r['view'] for r in results],**details},ensure_ascii=False))


def review():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        tab=browser.new_page(viewport={'width':1440,'height':1080})
        tab.goto(PAGE.as_uri(),wait_until='load')
        tab.wait_for_function('getComputedStyle(document.querySelector("main")).opacity==="1"')
        assert tab.locator('.resource').count()==18
        tab.screenshot(path=str(CACHE/'overview.png'),full_page=True,animations='disabled')
        browser.close()
    print(json.dumps({'review':'overview recaptured after entrance animation','source_changed':False}))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase',choices=['inspect','verify','review'])
    args = parser.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True)
    {'inspect':inspect,'verify':verify,'review':review}[args.phase]()
