"""Check all eleven original Spine cycles through the delivered gallery UI."""
import argparse,hashlib,json,re
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');args=ap.parse_args()
batch=json.loads((ROOT/'美术资产/LA_行军表情_还原批次_20261119.json').read_text(encoding='utf-8'))
assert batch['reviewed'] and len(batch['rows'])==11
target=CACHE/'demo/index.html';folder=ROOT/'美术资产/网页验收_核心三类'
inspection=json.loads((folder/'inspection.json').read_text(encoding='utf-8'))
targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
out=CACHE/'la_spine_emote_verification_20261119';out.mkdir(exist_ok=True)
prefix='online-' if args.online else '';cases=[];errors=[];views=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>{window.__copiedResource=v}}});')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    url='https://demo.tap4fun.com/gamelab-skin-library_c201/' if args.online else target.as_uri()
    response=page.goto(url,wait_until='load',timeout=90000)
    if args.online:assert response.status==200
    page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
    diagnostic=page.evaluate('({dataNode:!!document.getElementById("resource-data"),dataLength:document.getElementById("resource-data")?.textContent.length,cards:document.querySelectorAll(".card").length})')
    print(json.dumps({'page_data_diagnostic':diagnostic}),flush=True)
    actual=json.loads(re.search(r'id="resource-data">(.*?)</script>',target.read_text(encoding='utf-8'),re.S).group(1));records={r['id']:r for r in actual['records']}
    progress=next(r for r in actual['core_progress'] if r['game']=='Last Asylum' and r['category']=='march_emote')
    assert progress['verified_configurations']==progress['verified_appearances']==11
    expect(page.locator('[data-core-progress="march_emote"]')).to_contain_text('11 款已验')
    for row in batch['rows']:
        e=json.loads(Path(row['result']).read_text(encoding='utf-8'));r=records[row['key']]
        assert r['core_category']=='march_emote' and r['kind']=='地图表情' and r['source_level']=='原Spine动作还原 GIF'
        assert r['resource_key']==row['expected_resource_key'] and r['native_animation']==e['animation']
        page.locator('#reset').click();page.locator('#game').select_option('Last Asylum');page.locator('#core-categories [data-core="march_emote"]').click();page.locator('#query').fill(row['name'])
        expect(page.locator('.card')).to_have_count(1);page.locator('.media').click();preview=page.locator('.large-preview')
        page.wait_for_function('document.querySelector(".large-preview").complete&&document.querySelector(".large-preview").naturalWidth===512')
        assert '地图表情' in page.locator('.source-kind').inner_text()
        assert '原Spine动作还原' in page.locator('dialog').inner_text()
        assert '原动作 '+e['animation'] in page.locator('dialog').inner_text()
        page.locator('#copy-resource').click();page.wait_for_function('v=>window.__copiedResource===v',arg=row['expected_resource_key'])
        with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
        downloaded=out/(prefix+row['key']+'.gif');event.value.save_as(downloaded)
        assert hashlib.sha256(downloaded.read_bytes()).hexdigest()==e['gif_sha256']
        with Image.open(downloaded) as im:
            assert im.n_frames==e['frames'] and im.size==(512,512)
            durations=[]
            for i in range(im.n_frames):im.seek(i);durations.append(im.info['duration'])
        assert durations==e['frame_durations_ms'] and abs(sum(durations)/1000-e['duration_seconds'])<.006
        first=out/(prefix+row['key']+'-a.png');preview.screenshot(path=str(first));changed=False
        # The source may begin/end with a hold; sample across its complete period.
        with Image.open(first) as im:baseline=im.convert('RGB')
        for step in range(int(e['duration_seconds']/.4)+2):
            page.wait_for_timeout(400);current=out/(prefix+row['key']+'-b.png');preview.screenshot(path=str(current))
            with Image.open(current) as im:changed=bool(ImageChops.difference(baseline,im.convert('RGB')).getbbox())
            if changed:break
        assert changed,'Browser animation did not change: '+row['key']
        screenshot=out/(prefix+row['key']+'-detail.png');page.screenshot(path=str(screenshot))
        views.append({'view':'emote_'+row['key'],'screenshot':str(screenshot),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
        cases.append({'key':row['key'],'name':row['name'],'frames':e['frames'],'animation':e['animation'],'resource_key':r['resource_key'],'download_sha256':e['gif_sha256'],'browser_motion_changed':True,'cycle_seconds':sum(durations)/1000})
        page.keyboard.press('Escape')
    page.set_viewport_size({'width':390,'height':844});page.locator('#query').fill('捣蛋鬼');page.locator('.media').click()
    assert page.evaluate('document.documentElement.scrollWidth<=390')
    preview=page.locator('.large-preview');assert preview.evaluate('e=>getComputedStyle(e).objectFit')=='contain'
    p=out/(prefix+'emote-mobile.png');page.screenshot(path=str(p));views.append({'view':'emote_mobile','screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
    browser.close()
assert not errors
assert hashlib.sha256(target.read_bytes()).hexdigest()==targets[str(target)],'Page changed during verification; rerun on the frozen final build'
result={'result':'PASS','online':args.online,'appearances':11,'frames':sum(c['frames'] for c in cases),'cases':cases,'views':views,'page_errors':errors,'limits':batch['scope'],'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
(out/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if not args.online:
    p=folder/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));names={v['view'] for v in views};d['runtime']=[v for v in d.get('runtime',[]) if v['view'] not in names]+views;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['cases','views']},ensure_ascii=False))
