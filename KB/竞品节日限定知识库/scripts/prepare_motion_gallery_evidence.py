"""Observe current gallery DOM and data bindings before motion-preview UI changes."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ROOT/'美术资产/网页验收_动态外显'
TARGETS=[CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_eight_skin_catalog.py']
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    tab=browser.new_page(viewport={'width':1440,'height':1080})
    tab.goto((CACHE/'八款游戏_皮肤资源.html').as_uri())
    tab.locator('#game').select_option('Dark War');tab.locator('#kind').select_option('行军外观')
    actual=tab.locator('.card').first.evaluate('e=>({parent:e.parentElement.id,columns:getComputedStyle(e.parentElement).gridTemplateColumns,mediaHeight:getComputedStyle(e.querySelector(".media")).height,fit:getComputedStyle(e.querySelector("img")).objectFit,badge:e.querySelector(".badge").textContent})')
    tab.locator('.media').first.click()
    detail=tab.locator('#detail-body').evaluate('e=>({parent:e.parentElement.id,width:e.getBoundingClientRect().width,fit:getComputedStyle(e.querySelector("img")).objectFit,sourceLinkCount:e.querySelectorAll("a").length})')
    browser.close()
inspection={'references':[str(ROOT/'美术资产/八款资源目录_修订与接管.md'),str(ROOT/'scripts/verify_appearance_gallery.py')],'targets':[str(p) for p in TARGETS],
 'nodes':[{'path':'main/gallery/card/media/badge','parent_chain':['html','body','main.shell','section#gallery','article.card','button.media'],'layout_owner':'existing four/two-column gallery CSS; media image object-fit contain','layout':actual,'binding_review':'Current Dark War march cards use exact-config model thumbnails, not animation. Replace only verified original model+clip bindings with reconstructed GIF and explicit partial-render qualification. Keep game/theme/type filters and image pool.'},
 {'path':'dialog/detail-body/preview','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'existing native dialog and large-preview CSS','layout':detail,'binding_review':'Detail currently shows image label, attribution and original model downloads. Add original clip/bundle evidence and acceptance scope; static previews do not establish motion. Set-member pictures do not establish combined appearance.'}]}
p=FOLDER/'inspection.json';p.write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
m=FOLDER/'gui-evidence.json';d=json.loads(m.read_text(encoding='utf-8'));d['inspection']=str(p);m.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'observed':actual,'detail':detail,'inspection':str(p)},ensure_ascii=False))
