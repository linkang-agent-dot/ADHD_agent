"""Headless report acceptance. localhost only, no desktop/Unity control."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote
from threading import Thread
import hashlib, json, functools, time

OUT=Path(__file__).resolve().parent
OLD=OUT.parent/'验收_20261030'
TARGET=OLD/'分享版/节日集卡册_验收_20261101.html'
SOURCE=TARGET.with_name('节日集卡册_验收_20261031_黑金礼包版.html')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=BeautifulSoup(SOURCE.read_text(encoding='utf-8'),'html.parser')
t=BeautifulSoup(TARGET.read_text(encoding='utf-8'),'html.parser')
oldtables=[[row.get_text(' ',strip=True) for row in tb.select('tr')] for tb in s.select('section')[3].select('table')]
newtables=[[row.get_text(' ',strip=True) for row in tb.select('tr')] for tb in t.select('#numbers table')]
assert oldtables==newtables,'reward tables changed'
assert len(newtables)==13
payload=json.loads(t.select_one('#evidence-json').string)
asset=json.loads(t.select_one('#asset-json').string)
assert len(payload['model_rows'])==4
assert payload['model_rows'][2]['usd_median']==19.99
assert round(payload['model_rows'][3]['usd_median'],2)==31.95
for key,value in asset.items(): assert value.startswith('data:'),key
assert not t.select('[src^="http"],[href^="http"],iframe')
static={'reward_tables_exact_match':True,'reward_table_count':len(newtables),'standalone_assets':True,'source_sha256':sha(SOURCE),'output_sha256':sha(TARGET)}

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(TARGET.parent)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'+quote(TARGET.name)
result={'static':static,'desktop':{},'mobile':{},'console_errors':[],'external_requests':[],'screenshots':[]}

def snap(page,name):
    path=OUT/name
    page.screenshot(path=str(path),animations='disabled',full_page=False)
    result['screenshots'].append(str(path));return str(path)
def bounds(page):
    return page.evaluate('''()=>({viewport:innerWidth,body:document.documentElement.scrollWidth,overflow:[...document.querySelectorAll('main,section,.module-browser,.module-panel,.calculator,.states-grid,.status-card,.section-head')].filter(e=>e.getClientRects().length).filter(e=>e.getBoundingClientRect().right>innerWidth+1||e.getBoundingClientRect().left< -1).map(e=>e.id||e.className)})''')
def set_days(page,n):
    slider=page.locator('#buy-days');slider.focus();slider.press('Home')
    for _ in range(n): slider.press('ArrowRight')
def inspect_fonts(page):
    return page.evaluate('''()=>{let bad=[];for(const e of document.querySelectorAll('body *')){if(['SCRIPT','STYLE','SOURCE','OPTION'].includes(e.tagName)||!e.getClientRects().length)continue;let own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(own&&parseFloat(getComputedStyle(e).fontSize)<14)bad.push([e.tagName,e.className,getComputedStyle(e).fontSize]);}return bad;}''')
try:
 with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--disable-gpu'])
    page=browser.new_page(viewport={'width':1440,'height':1080},device_scale_factor=1)
    page.on('pageerror',lambda e:result['console_errors'].append(str(e)))
    page.on('request',lambda r:result['external_requests'].append(r.url) if not r.url.startswith(('data:','blob:','http://127.0.0.1:')) else None)
    page.goto(url,wait_until='load',timeout=90000)
    page.wait_for_function("document.querySelector('#review-video').readyState>=1",timeout=30000)
    result['desktop']['bounds']=bounds(page)
    assert result['desktop']['bounds']['body']==1440 and not result['desktop']['bounds']['overflow']
    assert not inspect_fonts(page),'small text'
    result['desktop']['body_font']=page.locator('body').evaluate('(e)=>getComputedStyle(e).fontSize')
    result['desktop']['latest_duration']=page.locator('video').evaluate('(v)=>v.duration')
    assert 104<result['desktop']['latest_duration']<106
    snap(page,'新版_桌面首屏.png')
    page.locator('#recording').scroll_into_view_if_needed();snap(page,'新版_录屏置顶.png')
    # Play and seek the original clip, rather than only inspecting src/labels.
    page.locator('[data-seek="33.59"]').click()
    page.wait_for_function('document.querySelector("video").currentTime>=33.5')
    page.wait_for_timeout(350)
    assert page.locator('video').evaluate('(v)=>!v.paused')
    result['desktop']['latest_seek_play']=page.locator('video').evaluate('(v)=>({time:v.currentTime,paused:v.paused})')
    page.locator('video').evaluate('(v)=>v.pause()')
    page.locator('[data-recording="album"]').click()
    page.wait_for_function('document.querySelector("video").readyState>=1&&document.querySelector("video").duration<70')
    result['desktop']['album_duration']=page.locator('video').evaluate('(v)=>v.duration')
    assert 57<result['desktop']['album_duration']<60
    page.locator('[data-seek="36.68"]').click();page.wait_for_function('document.querySelector("video").currentTime>=36.6')
    result['desktop']['album_seek']=True
    page.locator('video').evaluate('(v)=>v.pause()')
    page.locator('[data-recording="bundle"]').click()
    page.wait_for_function('document.querySelector("video").readyState>=1&&document.querySelector("video").duration>100')
    # Exactly one screenshot displayed for each of the seven modules.
    modules=[]
    for i in range(7):
        page.locator(f'[data-module="{i}"]').click()
        visible=page.locator('.module-panel:visible')
        assert visible.count()==1
        visible.locator('img').wait_for(state='visible')
        page.wait_for_function(f'document.querySelector("#module-panel-{i} img").naturalWidth>0')
        modules.append({'module':i+1,'panel':visible.get_attribute('id'),'asset':visible.locator('img').get_attribute('data-asset')})
    assert len(set(m['asset'] for m in modules))==7
    result['desktop']['modules']=modules
    page.locator('[data-module="0"]').click();page.locator('[data-module="0"]').press('End')
    assert page.locator('[data-module="6"]').get_attribute('aria-selected')=='true'
    page.locator('#modules').scroll_into_view_if_needed();snap(page,'新版_七模块选中皮肤礼包.png')
    page.locator('#module-panel-6 [data-zoom]').click();assert page.locator('dialog').is_visible()
    snap(page,'新版_截图放大.png');page.keyboard.press('Escape');assert not page.locator('dialog').is_visible()
    result['desktop']['keyboard_tabs_and_zoom']=True
    # All reward detail tables render; nested 54-card list can be opened.
    for d in page.locator('#numbers > details').all():
        if not d.evaluate('(e)=>e.open'): d.locator('summary').first.click()
    nested=page.locator('#numbers details.details')
    for d in nested.all():
        if not d.evaluate('(e)=>e.open'): d.locator('summary').first.click()
    assert page.locator('#numbers table:visible').count()==13
    result['desktop']['reward_tables_visible']=13
    page.locator('#reward-3').scroll_into_view_if_needed();snap(page,'新版_单盒价值与口径.png')
    page.locator('#buy-start').select_option('pass');set_days(page,3)
    assert page.locator('#budget-total').inner_text()=='$28.96'
    page.locator('#buy-start').select_option('bundle');assert page.locator('#budget-total').inner_text()=='$58.96'
    page.locator('#buy-start').select_option('none');assert page.locator('#budget-total').inner_text()=='$14.97'
    set_days(page,0);assert page.locator('#budget-total').inner_text()=='$0.00'
    page.locator('#buy-start').select_option('pass');set_days(page,21);assert page.locator('#budget-total').inner_text()=='$82.78'
    set_days(page,3);result['desktop']['budget_cases']=['pass3=28.96','bundle3=58.96','none3=14.97','none0=0','pass21=82.78']
    page.locator('#budget').scroll_into_view_if_needed();snap(page,'新版_奖励预算.png')
    page.locator('#progress').scroll_into_view_if_needed();snap(page,'新版_分层收集百分比.png')
    languages=[]
    for lang in ['cn','de','ru']:
        page.locator(f'[data-language="{lang}"]').click()
        for mode in ['popup','tab']:
            assert page.locator('#'+mode+'-state').get_attribute('src')==asset[mode+'_'+lang]
        languages.append(lang)
    result['desktop']['six_states']=languages
    page.locator('#states').scroll_into_view_if_needed();snap(page,'新版_最新俄语双入口.png')
    with page.expect_download() as d:
        page.locator('#download-evidence').click()
    download=d.value;download.save_as(OUT/'浏览器实际下载_验收依据.json')
    assert json.loads((OUT/'浏览器实际下载_验收依据.json').read_text(encoding='utf-8'))['current_business']['standalone_pass_usd']==19.99
    result['desktop']['json_download']=True
    result['desktop']['broken_images']=page.evaluate('()=>[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.alt)')
    assert not result['desktop']['broken_images']
    # Same final URL on a phone viewport, with actual module/price/language actions.
    mobile=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mobile.on('pageerror',lambda e:result['console_errors'].append(str(e)))
    mobile.goto(url,wait_until='load',timeout=90000)
    mobile.wait_for_function('document.querySelector("video").readyState>=1',timeout=30000)
    assert not inspect_fonts(mobile)
    result['mobile']['bounds_top']=bounds(mobile);assert result['mobile']['bounds_top']['body']==390
    snap(mobile,'新版_手机首屏.png')
    mobile.locator('#modules').scroll_into_view_if_needed()
    for i in range(7):
        mobile.locator(f'[data-module="{i}"]').click()
        assert mobile.locator('.module-panel:visible').count()==1
        assert not bounds(mobile)['overflow']
    snap(mobile,'新版_手机七模块.png')
    mobile.locator('#module-panel-6 [data-zoom]').click();assert mobile.locator('dialog').is_visible();mobile.locator('#close-zoom').click()
    mobile.locator('#buy-start').select_option('bundle');set_days(mobile,3)
    assert mobile.locator('#budget-total').inner_text()=='$58.96'
    mobile.locator('#calculator').scroll_into_view_if_needed();snap(mobile,'新版_手机预算.png')
    mobile.locator('[data-language="ru"]').click();mobile.locator('#states').scroll_into_view_if_needed();snap(mobile,'新版_手机六态.png')
    result['mobile']['bounds_end']=bounds(mobile)
    assert not result['mobile']['bounds_end']['overflow'] and result['mobile']['bounds_end']['body']==390
    result['mobile']['seven_modules_zoom_budget_language']=True
    result['mobile']['font_floor']=14
    # Check compact 360px width as well, without generating another screenshot set.
    mobile.set_viewport_size({'width':360,'height':800})
    assert bounds(mobile)['body']==360 and not bounds(mobile)['overflow']
    result['mobile']['width_360_pass']=True
    browser.close()
finally:
 server.shutdown()
 (OUT/'浏览器验收.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
assert not result['console_errors'] and not result['external_requests']
print(json.dumps({**static,'desktop_pass':True,'mobile_pass':True,'screenshots':len(result['screenshots']),'external_requests':result['external_requests'],'console_errors':result['console_errors']},ensure_ascii=False))
