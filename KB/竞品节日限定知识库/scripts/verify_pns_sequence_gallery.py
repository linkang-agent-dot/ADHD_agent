"""Verify the exact default infantry GIF, original-file download, copy binding and mobile detail."""
import argparse,hashlib,json,re
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ROOT/'美术资产/网页验收_P&S初始行军GIF'
ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');a=ap.parse_args()
out=CACHE/'pns_sequence_verification_20261119';out.mkdir(exist_ok=True)
prefix='online-' if a.online else ''
target=CACHE/'demo/index.html';payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',target.read_text(encoding='utf-8'),re.S).group(1))
record=next(r for r in payload['records'] if r['id']=='puzzles_and_survival-skin-march-1')
proof=json.loads((ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json').read_text(encoding='utf-8'))
assert record['resource_key']=='army' and record['image']['frames']==8 and record['is_default']
assert record['source_level']=='原序列帧还原 GIF' and not record.get('original_client_preview')
assert record['image']['ref']==proof['sha256']
inspection=json.loads((FOLDER/'inspection.json').read_text(encoding='utf-8'));targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
views=[];errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>{window.__copiedResource=value}}});')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    response=page.goto('https://demo.tap4fun.com/gamelab-skin-library_c201/' if a.online else target.as_uri(),wait_until='load',timeout=90000)
    if a.online:assert response.status==200
    page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
    page.locator('#game').select_option('P&S');page.locator('#kind').select_option('行军外观');page.locator('#query').fill('初始')
    card=page.locator('.card[data-resource="puzzles_and_survival-skin-march-1"]');expect(card).to_be_visible();expect(page.locator('.card')).to_have_count(1)
    assert card.locator('img').get_attribute('src').startswith('data:image/gif;')
    card.locator('.media').click();preview=page.locator('.large-preview');expect(preview).to_be_visible()
    assert '原序列帧还原' in page.locator('dialog .warning').inner_text()
    first=out/(prefix+'motion-a.png');second=out/(prefix+'motion-b.png')
    preview.screenshot(path=str(first));page.wait_for_timeout(330);preview.screenshot(path=str(second))
    with Image.open(first) as x,Image.open(second) as y:assert ImageChops.difference(x.convert('RGB'),y.convert('RGB')).getbbox()
    page.locator('#copy-resource').click();page.wait_for_function('window.__copiedResource==="army"')
    with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
    downloaded=out/(prefix+'downloaded-default-march.gif');event.value.save_as(downloaded)
    assert hashlib.sha256(downloaded.read_bytes()).hexdigest()==proof['sha256']
    with Image.open(downloaded) as im:
        assert im.n_frames==8
        times=[]
        for i in range(8):im.seek(i);times.append(im.info['duration']);im.convert('RGB').load()
    assert times==[100]*8
    with page.expect_download() as event:page.locator('#download-native-manifest').click()
    manifest=out/(prefix+'downloaded-bundle-manifest.json');event.value.save_as(manifest)
    m=json.loads(manifest.read_text(encoding='utf-8'));assert len(m['files'])==3
    assert all(len(f['sha256'])==64 and f['source_url'].startswith('https://gamelab.tap4fun.com/') for f in m['files'])
    for view,width,height in [('pns_default_march',1440,1080),('pns_default_mobile',390,844)]:
        page.set_viewport_size({'width':width,'height':height});page.locator('dialog').evaluate('e=>e.scrollTop=0')
        box=preview.bounding_box();assert box and box['width']>0 and box['x']>=0 and box['x']+box['width']<=width+1
        shot=out/(prefix+view+'.png');page.screenshot(path=str(shot))
        views.append({'view':view,'screenshot':str(shot),'checks':{k:True for k in ['bounds','text','resources','interaction_states']},'tested_targets':targets})
    browser.close()
assert not errors
result={'result':'PASS','online':a.online,'record':record['id'],'frames':8,'cycle_seconds':.8,'download_sha256':proof['sha256'],'copy_resource':'army','original_bundle_files':3,'browser_animation_changed':True,'native_client_video':False,'page_errors':errors,'views':views,'limits':'Default two-infantry source reconstruction only. Isolated login and clipboard stubs; no real SSO identity or OS clipboard operation.'}
(out/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if not a.online:
    p=FOLDER/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));d['runtime']=[r for r in d.get('runtime',[]) if r['view'] not in ['pns_default_march','pns_default_mobile']]+views;d['targets']=targets;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='views'},ensure_ascii=False))
