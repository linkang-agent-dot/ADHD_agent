"""Inspect the previous page's live bindings before replacing empty rows with an image gallery."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ROOT/'美术资产/网页验收_外显图库'
TARGETS=[CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_eight_skin_catalog.py',ROOT/'scripts/enrich_skin_catalog.py',ROOT/'scripts/extend_other_appearances.py']
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);tab=browser.new_page(viewport={'width':1440,'height':1080});tab.goto((CACHE/'八款游戏_皮肤资源.html').as_uri())
    actual=tab.locator('.resource').first.evaluate('e=>({grid:getComputedStyle(e).gridTemplateColumns,parent:e.parentElement.id,children:e.children.length,thumb:getComputedStyle(e.querySelector(".thumb")).width})')
    browser.close()
inspection={'references':[str(ROOT/'美术资产/八款资源目录_修订与接管.md'),str(ROOT/'scripts/resource_hub.html.template')],
 'targets':[str(p) for p in TARGETS],
 'nodes':[{'path':'main/resource-list/resource','parent_chain':['html','body','main','section','resource-list','list'],
 'layout_owner':'old responsive grid list and thumb/name-cell CSS','layout':actual,
 'binding_review':'Existing list has 1434 records but only 315 images. User rejected no-preview and members-see-details cards. Query actual UI/source indexes; display real inline media as a gallery, separately account missing originals without empty cards. New kinds use explicit enums and item descriptions. Keep source-level download and acquisition fields.'},
 {'path':'planned main/gallery/card + dialog/member-gallery','parent_chain':['html','body','main'],
 'layout_owner':'CSS grid repeat(auto-fill,minmax(240px,1fr)), aspect-ratio preview, responsive toolbar and native dialog',
 'layout':{'max_width':1440,'media_object_fit':'contain','body_font':16,'mobile_columns':2,'preview_height':240},
 'binding_review':'Only exact-bound original images or original playback are rendered as media. Set cards require member images; dialog shows each available member image directly with missing-original counts explicit. Download/source URLs from observed authenticated metadata; no key embedded.'}]}
p=FOLDER/'inspection.json';p.write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
m=FOLDER/'gui-evidence.json';data=json.loads(m.read_text(encoding='utf-8'));data['inspection']=str(p);m.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'inspection':str(p),'observed':actual},ensure_ascii=False))
