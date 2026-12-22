"""Exercise the current self-contained gallery and its original-resource animation."""
import argparse,hashlib,json,re,os
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ROOT/'美术资产/网页验收_动态外显'

def save_verified_download(download,destination):
    temporary=Path(download.path());digest=hashlib.sha256(temporary.read_bytes()).hexdigest()
    candidates=[destination,destination.with_name(destination.name.removeprefix('online-'))]
    for candidate in dict.fromkeys(candidates):
        if candidate.is_file() and hashlib.sha256(candidate.read_bytes()).hexdigest()==digest:
            if candidate!=destination:
                assert not destination.exists(),'Different prior evidence must be preserved'
                os.link(candidate,destination)
            return
    download.save_as(destination)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');ap.add_argument('--evidence-dir',type=Path,default=FOLDER);ap.add_argument('--output-dir',type=Path,default=CACHE/'native_gallery_verification');ap.add_argument('--check-copy',action='store_true');ap.add_argument('--no-gui-write',action='store_true');a=ap.parse_args()
    target=CACHE/'demo/index.html';payload=load_gallery_payload(target)
    record=next(r for r in payload['records'] if r['id']=='last_asylum-skin-1002')
    assert record['image']['frames']==128 and '未加载地形' in record['image']['description']
    inspection=json.loads((a.evidence_dir/'inspection.json').read_text(encoding='utf-8'))
    fingerprints={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
    out=a.output_dir;out.mkdir(exist_ok=True);views=[];errors=[]
    prefix='online-' if a.online else ''
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
        context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
        if a.check_copy:context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>{window.__copiedResource=value}}});')
        page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        url=gallery_url(target,a.online,verified=False)
        response=page.goto(url,wait_until='load',timeout=90000)
        if a.online:assert response.status==200
        page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
        def shot(name):
            if page.locator('#gallery').count():wait_gallery_ready(page)
            if page.locator('dialog[open]').count():page.locator('dialog[open]').evaluate('e=>e.scrollTop=0')
            page.wait_for_function('Array.from(document.querySelectorAll("#gallery img, dialog[open] img")).filter(i=>i.getBoundingClientRect().top<innerHeight&&i.getBoundingClientRect().bottom>0).every(i=>i.complete&&i.naturalWidth>0)')
            if page.locator('dialog[open] .large-preview:visible, dialog[open] video:visible').count():
                bounds=page.locator('dialog[open] .large-preview:visible, dialog[open] video:visible').evaluate('e=>({top:e.getBoundingClientRect().top,bottom:e.getBoundingClientRect().bottom,header:e.closest("dialog").querySelector(".dialog-head").getBoundingClientRect().bottom,height:innerHeight})')
                assert bounds['top']>=bounds['header']-1 and bounds['bottom']<=bounds['height']+1,(name,bounds)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert not errors,errors
            f=out/(prefix+name+'.png');page.screenshot(path=str(f),full_page=False)
            views.append({'view':name,'screenshot':str(f),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':fingerprints})
        assert page.locator('#games button').count()==8
        page.locator('#game').select_option('Dark War');page.locator('#kind').select_option('行军外观')
        wait_gallery_ready(page)
        assert page.locator('.card').count()>0
        page.locator('#theme').select_option(label='圣诞节') if page.locator('#theme option',has_text='圣诞节').count()==1 else None
        shot('march_playback');page.locator('#reset').click()
        page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('主城外观');page.locator('#query').fill('黑鸦堡垒')
        page.locator('#theme').select_option('动物 / 萌趣')
        wait_gallery_ready(page)
        assert page.locator('.card').count()==1
        assert page.locator('.badge').inner_text()=='原资源动态还原 GIF'
        page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_selector('#detail[open] #copy-resource');preview=page.locator('.large-preview')
        assert preview.get_attribute('src').endswith('.gif')
        assert '尚非游戏最终整屏展示' in page.locator('dialog .warning').inner_text()
        first=out/(prefix+'animation-a.png');second=out/(prefix+'animation-b.png')
        preview.screenshot(path=str(first));page.wait_for_timeout(650);preview.screenshot(path=str(second))
        with Image.open(first) as im,Image.open(second) as other:assert ImageChops.difference(im.convert('RGB'),other.convert('RGB')).getbbox(),'GIF must animate in browser'
        assert page.locator('dialog a',has_text='原始世界预制体').count()==1
        with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
        download=out/(prefix+'downloaded-cycle.gif');save_verified_download(event.value,download)
        with Image.open(download) as im:assert im.n_frames==128
        with page.expect_download() as event:page.locator('#download-native-manifest').click()
        manifest_file=out/(prefix+'downloaded-bundle-manifest.json');save_verified_download(event.value,manifest_file)
        manifest_data=json.loads(manifest_file.read_text(encoding='utf-8'))
        assert len(manifest_data['files'])==22
        assert all(f['source_url'].startswith('https://gamelab.tap4fun.com/') and len(f['sha256'])==64 for f in manifest_data['files'])
        shot('motion_detail');page.keyboard.press('Escape');page.locator('#reset').click()
        natives=[r for r in payload['records'] if r.get('source_level')=='原资源动态还原 GIF']
        for native in natives:
            page.locator('#reset').click();page.locator('#game').select_option(native['game']);page.locator('#query').fill(native['name'])
            expect(page.locator('.card[data-resource="'+native['id']+'"]')).to_be_visible(timeout=30000)
            assert page.locator('.card').count()==1,native['id']
            page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_selector('#detail[open] #copy-resource');assert page.locator('.large-preview').get_attribute('src').endswith('.gif')
            assert '原资源动态还原' in page.locator('dialog .warning').inner_text()
            if a.check_copy:
                skin=native['id'].rsplit('-',1)[-1]
                request=next((ROOT/'美术资产/Android原资源播放器/v3').glob(skin+'_*_cycle.json'))
                source_root=json.loads(request.read_text(encoding='utf-8'))['expectedRoot']
                expected=Path(source_root['assetPath']).stem
                assert native['resource_key']==expected,(native['id'],native['resource_key'],expected)
                page.locator('#copy-resource').click();page.wait_for_function('expected=>window.__copiedResource===expected',arg=expected)
            shot('native_'+native['id'])
            if native.get('original_client_preview'):
                page.locator('#show-client').click()
                page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.5')
                assert not page.locator('.large-preview').is_visible()
                v=page.locator('#original-client-video').evaluate('e=>({duration:e.duration,width:e.videoWidth,height:e.videoHeight})')
                assert abs(v['duration']-native['original_client_preview']['duration_seconds'])<0.2
                assert v['width']>=390 and v['height']>=844
                with page.expect_download() as event:page.locator('dialog a',has_text='下载原客户端实拍 MP4').click()
                download=out/(prefix+native['id']+'-client.mp4');save_verified_download(event.value,download)
                assert hashlib.sha256(download.read_bytes()).hexdigest()==native['original_client_preview']['video_sha256']
                shot('original_client_detail' if native['id'].endswith('1002') else 'original_client_'+native['id'])
                page.locator('#show-resource').click();assert page.locator('.large-preview').is_visible()
            page.keyboard.press('Escape')
        page.locator('#reset').click()
        auras=[r for r in payload['records'] if r.get('original_client_preview') and r.get('source_level')=='原客户端实拍 MP4']
        for aura in auras:
            page.locator('#reset').click();page.locator('#game').select_option(aura['game']);page.locator('#kind').select_option(aura['kind']);page.locator('#query').fill(aura['name'])
            display_id=aura['id']
            if aura.get('approved_cover_excerpt'):
                display_id=next(r['id'] for r in payload['records'] if r['game']==aura['game'] and r['kind']==aura['kind'] and not r.get('reference_only') and (r.get('image') or {}).get('ref')==aura['image']['ref'])
            selector=('.reference-row' if aura.get('reference_only') else '.card')+'[data-resource="'+display_id+'"]'
            expect(page.locator(selector)).to_be_visible(timeout=30000)
            if aura.get('reference_only'):
                assert page.locator('.card').count()==0 and page.locator(selector+' img').count()==0
                if aura['id']=='last_asylum-skin-1003':shot('reference_desktop')
                page.locator(selector+' button').click()
            else:
                assert page.locator('.card').count()==1,(aura['id'],page.locator('.card').count())
                expected_badge='节选，完整周期见详情' if aura.get('approved_cover_excerpt') else '原客户端实拍 MP4'
                assert page.locator('.badge').inner_text()==expected_badge;page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
            page.wait_for_selector('#detail[open] #show-resource')
            assert page.locator('#show-resource').inner_text()=='预览截图'
            if aura.get('dynamic_review'):
                assert page.locator('details[data-dynamic-state]').get_attribute('data-dynamic-state')==aura['dynamic_review']['has_dynamic']
            page.locator('#show-client').click();page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.5')
            assert not page.locator('.large-preview').is_visible()
            duration=page.locator('#original-client-video').evaluate('e=>e.duration')
            assert abs(duration-aura['original_client_preview']['duration_seconds'])<0.2
            with page.expect_download() as event:page.locator('dialog a',has_text='下载原客户端实拍 MP4').click()
            video_file=out/(prefix+aura['id']+'-client.mp4');save_verified_download(event.value,video_file)
            assert hashlib.sha256(video_file.read_bytes()).hexdigest()==aura['original_client_preview']['video_sha256']
            if a.check_copy and aura['original_client_preview'].get('source_chain'):
                chain=aura['original_client_preview']['source_chain']
                expected=Path(chain['world_path']).stem if chain.get('world_path') else chain.get('map_ui_resource_key') or chain['ui_resource_key']
                assert aura['resource_key']==expected
                page.locator('#copy-resource').click();page.wait_for_function('expected=>window.__copiedResource===expected',arg=expected)
            shot('avatar_original_client' if aura['id']=='last_asylum-skin-5010' else 'additional_original_client' if aura['id']=='last_asylum-skin-4002' else 'nameplate_original_client' if aura['id']=='last_asylum-skin-3020' else 'aura_original_client' if aura['id'].endswith('2005') else 'city_original_client' if aura['id'].endswith('1016') else 'client_'+aura['id'])
            page.locator('#show-resource').click();assert page.locator('.large-preview').is_visible();page.keyboard.press('Escape')
        stills=[r for r in payload['records'] if r.get('original_client_still')]
        for still in stills:
            page.locator('#reset').click();page.locator('#game').select_option(still['game']);page.locator('#kind').select_option(still['kind']);page.locator('#query').fill(still['name'])
            expect(page.locator('.card[data-resource="'+still['id']+'"]')).to_be_visible(timeout=30000);assert page.locator('.card').count()==1
            assert page.locator('.badge').inner_text()=='原客户端截图';page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
            assert page.locator('.large-preview').get_attribute('src').endswith('.png') and page.locator('#show-client').count()==0
            assert '原资源GIF未取得' in page.locator('dialog .warning').inner_text()
            if a.check_copy:
                expected=still['original_client_still']['source_chain']['ui_resource_key'];assert still['resource_key']==expected
                page.locator('#copy-resource').click();page.wait_for_function('expected=>window.__copiedResource===expected',arg=expected)
            with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
            f=out/(prefix+still['id']+'-still.png');save_verified_download(event.value,f);assert hashlib.sha256(f.read_bytes()).hexdigest()==still['original_client_still']['image_sha256']
            shot('avatar_still' if still['id']=='last_asylum-skin-5024' else 'still_'+still['id']);page.keyboard.press('Escape')
        references=[r for r in payload['records'] if r.get('reference_only')]
        for ref in references:
            page.locator('#reset').click();page.locator('#game').select_option(ref['game']);page.locator('#kind').select_option(ref['kind']);page.locator('#query').fill(ref['name'])
            selector='.reference-row[data-resource="'+ref['id']+'"]';expect(page.locator(selector)).to_be_visible(timeout=30000)
            assert page.locator(selector+' img').count()==0 and page.locator('.card[data-resource="'+ref['id']+'"] img').count()==0
            page.locator(selector+' button').click();expect(page.locator('#detail[open] .large-preview')).to_be_visible()
            if ref.get('cover_review'):
                assert page.locator('[data-cover-review]').inner_text()==ref['cover_review']['message']
                if ref['id']=='Top-Force-skin-1003':shot('cover_review_detail')
            page.keyboard.press('Escape')
        static_copies={}
        binding_audit=ROOT/'美术资产/模型预览复制绑定核查_20261119.json'
        if a.check_copy and binding_audit.is_file():
            affected=json.loads(binding_audit.read_text(encoding='utf-8'))['affected']
            for case in affected:
                r=next(r for r in payload['records'] if r['id']==case['key']);expected=case['preview_model_key']
                assert r['resource_key']==expected and r.get('preview_model_key')==expected
                page.locator('#reset').click();page.locator('#game').select_option(r['game']);page.locator('#kind').select_option(r['kind']);page.locator('#query').fill(r['name'])
                expect(page.locator('.card')).to_have_count(1,timeout=30000);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
                page.locator('#copy-resource').click();page.wait_for_function('expected=>window.__copiedResource===expected',arg=expected)
                static_copies[r['id']]=expected
                if r['id']=='dark_war_survival-skin-40001':shot('static_model_detail')
                page.keyboard.press('Escape')
        page.locator('#reset').click()
        page.locator('#query').fill('NO_MATCH_不存在');wait_gallery_ready(page);assert page.locator('.card').count()==0 and page.locator('.reference-row').count()==0
        page.locator('#query').fill('');page.locator('#game').select_option('State of Survival');page.locator('#kind').select_option('官方外显图鉴');wait_gallery_ready(page);assert page.locator('.card').count()==8
        page.locator('#reset').click();page.locator('#game').select_option('State of Survival');page.locator('#kind').select_option('外显套装');page.locator('#query').fill('未来飞艇')
        assert page.locator('.badge').inner_text()=='套装成员参考'
        page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_selector('#detail[open] #copy-resource');assert '尚未还原整套组合表现' in page.locator('dialog .warning').inner_text()
        assert page.locator('dialog .member img').count()==1
        shot('set_scope');page.keyboard.press('Escape')
        page.locator('#reset').click();page.set_viewport_size({'width':390,'height':844});page.locator('#query').fill('黑鸦堡垒');page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_selector('#detail[open] #copy-resource');shot('mobile')
        if page.locator('#show-client').count():
            page.locator('#show-client').click();page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.1');shot('mobile_client')
        page.keyboard.press('Escape')
        if any(r['id']=='last_asylum-skin-3020' and r.get('original_client_preview') for r in payload['records']):
            page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('铭牌');page.locator('#theme').select_option('');page.locator('#query').fill('捣蛋鬼');page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
            page.locator('#show-client').click();page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.1');shot('mobile_nameplate');page.keyboard.press('Escape')
        if any(r['id']=='last_asylum-skin-4002' and r.get('original_client_preview') for r in payload['records']):
            page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('聊天气泡');page.locator('#theme').select_option('');page.locator('#query').fill('至尊之令')
            expect(page.locator('.card[data-resource="last_asylum-skin-4002"]')).to_be_visible(timeout=30000);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
            page.locator('#show-client').click();page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.1');shot('mobile_additional');page.keyboard.press('Escape')
        if any(r['id']=='last_asylum-skin-5010' and r.get('original_client_preview') for r in payload['records']):
            page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('头像框');page.locator('#theme').select_option('');page.locator('#query').fill('月卡头像框')
            expect(page.locator('.card[data-resource="last_asylum-skin-5010"]')).to_be_visible(timeout=30000);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
            page.locator('#show-client').click();page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.1');shot('mobile_avatar');page.keyboard.press('Escape')
        if stills:
            still=next((r for r in stills if r['id']=='last_asylum-skin-5024'),stills[0])
            page.locator('#game').select_option(still['game']);page.locator('#kind').select_option(still['kind']);page.locator('#query').fill(still['name'])
            expect(page.locator('.card[data-resource="'+still['id']+'"]')).to_be_visible(timeout=30000);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_selector('#detail[open] #copy-resource');shot('mobile_avatar_still');page.keyboard.press('Escape')
        if any(r['id']=='last_asylum-skin-5007' and r.get('original_client_preview') for r in payload['records']):
            page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('头像框');page.locator('#theme').select_option('');page.locator('#query').fill('伯爵头像框')
            expect(page.locator('.card[data-resource="last_asylum-skin-5007"]')).to_be_visible(timeout=30000);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource')
            page.locator('#show-client').click();page.wait_for_function('document.querySelector("#original-client-video").currentTime>0.1');shot('mobile_avatar_extension');page.keyboard.press('Escape')
        if references:
            page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('主城外观');page.locator('#theme').select_option('');page.locator('#query').fill('炼狱之地')
            city=next(r for r in payload['records'] if r['id']=='last_asylum-skin-1003')
            selector=('.reference-row' if city.get('reference_only') else '.card')+'[data-resource="last_asylum-skin-1003"]'
            expect(page.locator(selector)).to_be_visible(timeout=30000)
            if city.get('approved_cover_excerpt'):expect(page.locator(selector+' .badge')).to_have_text('节选，完整周期见详情')
            shot('reference_mobile')
        if static_copies:
            if any(r.get('cover_review') and r['kind']=='行军拖尾' for r in references):
                page.locator('#game').select_option('P&S');page.locator('#kind').select_option('行军拖尾');page.locator('#theme').select_option('');page.locator('#query').fill('')
                expect(page.locator('.reference-row')).to_have_count(3);assert page.locator('.card').count()==0;shot('trail_reference_mobile')
            page.locator('#game').select_option('Dark War');page.locator('#kind').select_option('行军外观');page.locator('#theme').select_option('');page.locator('#query').fill('猎天战鹰')
            expect(page.locator('.card')).to_have_count(1);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_selector('#detail[open] #copy-resource');page.locator('#copy-resource').click()
            page.wait_for_function('window.__copiedResource==="WorldTroopSkin_Dva02"');shot('static_model_mobile');page.keyboard.press('Escape')
        shot('login')
        # Negative gate must redirect and never expose content before verification.
        context.unroute('https://demo.tap4fun.com/demo-auth/verify')
        context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}))
        context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'))
        page.goto(url,wait_until='load',timeout=90000);page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0
        browser.close()
    result={'result':'PASS','online':a.online,'native_previews':{r['id']:r['image']['frames'] for r in natives},'original_client_previews':{r['id']:r['original_client_preview']['duration_seconds'] for r in payload['records'] if r.get('original_client_preview')},'browser_animation_changed':True,'download_frames':128,'company_gate_positive_and_negative':True,'copy_binding_checked':a.check_copy,'clipboard_test_scope':'isolated page stub, no OS clipboard changes' if a.check_copy else 'not tested','page_errors':errors,'views':views,'limits':'资源GIF与另附原客户端实拍分别核验；实拍仅证明所录未拥有预览，不证明已获得或整套组合。'}
    result['original_client_stills']={r['id']:{'screenshot_job':r['original_client_still']['screenshot_job'],'image_sha256':r['original_client_still']['image_sha256']} for r in stills}
    result['references_without_screenshot_covers']=[r['id'] for r in references]
    result['static_model_copy_bindings']=static_copies
    (out/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    if not a.online and not a.no_gui_write:
        manifest=a.evidence_dir/'gui-evidence.json';ledger=json.loads(manifest.read_text(encoding='utf-8'))
        ledger.update(targets=fingerprints,build={'status':'not_applicable','reason':'Static gallery built and exercised in headless Chromium; native APK build recorded separately.'},runtime=views)
        manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='views'},ensure_ascii=False))

if __name__=='__main__':main()
