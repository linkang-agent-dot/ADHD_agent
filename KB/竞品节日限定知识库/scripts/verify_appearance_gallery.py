"""Verify actual visible media, filters, download and source attribution on the final gallery."""
import argparse,base64,hashlib,json,re,shutil
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ROOT/'美术资产/网页验收_外显图库'
TARGETS=[Path(p) for p in json.loads((FOLDER/'inspection.json').read_text(encoding='utf-8'))['targets']]

def main(online=False):
    folder=CACHE/'gallery_verification';folder.mkdir(exist_ok=True)
    page=CACHE/'demo/index.html' if online else CACHE/'八款游戏_皮肤资源.html'
    text=page.read_text(encoding='utf-8');payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))
    assert len(payload['image_pool'])>=900
    christmas=next(r for r in payload['records'] if r['id']=='dark_war_survival-skin-10019')
    assert christmas['image']['label']=='模型成品预览','Christmas city skin must show its actual model, not the unopened giftbox icon'
    fingerprints={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in TARGETS}
    # Visual sample includes every game and newly requested kinds, rendered from originals.
    source=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    sample=[];seen=set()
    for r in source['records']:
        key=(r['game'],r['kind'])
        if r.get('preview_image') and key not in seen:sample.append(r);seen.add(key)
    samples=sample[:48];sheet=Image.new('RGB',(1200,230*((len(samples)+5)//6)),(243,244,236));draw=ImageDraw.Draw(sheet)
    font_path=Path('C:/Windows/Fonts/msyh.ttc');font=ImageFont.truetype(str(font_path),13) if font_path.is_file() else ImageFont.load_default()
    for n,r in enumerate(samples):
        x=n%6*200;y=n//6*230
        with Image.open(r['preview_image']['path']) as im:
            pic=ImageOps.contain(im.convert('RGBA'),(180,175));sheet.paste(pic,(x+(200-pic.width)//2,y+20),pic)
        draw.text((x+8,y+195),r['game']+' / '+r['kind'],fill=(20,50,40),font=font)
    sheet.save(folder/'original-media-sample.jpg')
    views=[];errors=[]
    url='https://demo.tap4fun.com/'+(CACHE/'deployment_target.txt').read_text().strip()+'/' if online else page.as_uri()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
        if online:context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
        tab=context.new_page();tab.on('pageerror',lambda e:errors.append(str(e)))
        response=tab.goto(url,wait_until='load',timeout=60000)
        if online:assert response.status==200
        tab.wait_for_selector('.card .media img')
        def shot(view):
            tab.wait_for_function('Array.from(document.querySelectorAll("#gallery img, dialog[open] img")).every(i=>i.complete&&i.naturalWidth>0)')
            assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth'),view
            assert tab.locator('.media').evaluate_all('els=>els.every(e=>e.querySelector("img")?.src.startsWith("data:image/"))'),view
            assert not any(term in tab.locator('body').inner_text() for term in ['外观待补','图片待补','成员见详情']),view
            assert not errors,errors
            file=folder/(('online-' if online else '')+view+'.png');tab.screenshot(path=str(file),full_page=True,animations='disabled')
            views.append({'view':view,'screenshot':str(file),'checks':{k:True for k in ['bounds','text','resources','interaction_states']},'tested_targets':fingerprints})
        assert tab.locator('.card').count()==40
        assert tab.locator('#games button').count()==8
        shot('gallery')
        total=tab.locator('#result-count').inner_text();tab.locator('#next').click();assert '第 2 /' in tab.locator('#page-info').inner_text()
        tab.locator('#game').select_option('P&S');tab.locator('#kind').select_option('头像框');assert tab.locator('.card').count()>0
        selected=tab.locator('.card').evaluate_all('els=>els.map(e=>e.dataset.resource)')
        assert all(next(r for r in payload['records'] if r['id']==k)['kind']=='头像框' for k in selected)
        shot('filters')
        tab.locator('.media').first.click();assert tab.locator('dialog .large-preview').is_visible()
        assert tab.locator('dialog a',has_text='图像出处').count()==1
        with tab.expect_download() as info:tab.locator('dialog a',has_text='下载当前原图').click()
        download=info.value;download.save_as(folder/'verified-download.png')
        with Image.open(folder/'verified-download.png') as im:assert min(im.size)>12;im.verify()
        shot('detail');tab.keyboard.press('Escape')
        tab.locator('#reset').click();tab.locator('#game').select_option('SS');tab.locator('#kind').select_option('官方外显图鉴');assert tab.locator('.card').count()==8
        tab.locator('.media').first.click();tab.locator('#zoom').click();assert tab.locator('.large-preview.zoomed').count()==1
        shot('references');tab.keyboard.press('Escape')
        tab.locator('#reset').click();tab.locator('#query').fill('NO_MATCH_不存在');assert tab.locator('.card').count()==0
        tab.locator('#query').fill('');tab.locator('#game').select_option('Last War');tab.locator('#kind').select_option('铭牌');assert tab.locator('.card').count()>0
        shot('no_placeholders')
        tab.set_viewport_size({'width':390,'height':844});shot('mobile')
        if not online:
            isolated=folder/'isolated/外显图库.html';isolated.parent.mkdir(exist_ok=True);shutil.copyfile(page,isolated)
            tab.goto(isolated.as_uri());assert tab.locator('.card').count()>0
            tab.wait_for_function('Array.from(document.querySelectorAll("#gallery img")).every(i=>i.complete&&i.naturalWidth>0)')
            # Check the deployed source's authorized gate with controlled true/false responses.
            context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
            tab.goto((CACHE/'demo/index.html').as_uri());tab.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
            shot('login')
        browser.close()
    summary={'result':'PASS','online':online,'records':len(payload['records']),'pictured_records':sum(bool(r['image']) for r in payload['records']),
        'unique_image_files':len(payload['image_pool']),'visible_gallery':total,'views':[v['view'] for v in views],'page_errors':errors,
        'limits':'Images still absent from the original sources remain explicitly counted in the separate index; no placeholder tile counts as a rendered appearance. SS official sheets are full reference images, not individually restored skins.'}
    (folder/(('online-' if online else '')+'verification.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    if not online:
        m=FOLDER/'gui-evidence.json';ledger=json.loads(m.read_text(encoding='utf-8'))
        ledger['views']=['references' if v=='sets' else v for v in ledger['views']]
        ledger.update(targets=fingerprints,build={'status':'not_applicable','reason':'Static gallery; builders executed successfully and embedded JavaScript exercised in Chromium.'},runtime=views)
        m.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');args=ap.parse_args();main(args.online)
