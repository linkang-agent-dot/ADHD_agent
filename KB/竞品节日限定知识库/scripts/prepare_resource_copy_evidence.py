"""Observe the native world-preview/copy-field mismatch before correcting its binding."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
FOLDER=ROOT/'美术资产/网页验收_资源复制绑定'
targets=[CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_eight_skin_catalog.py',ROOT/'scripts/native_appearance_overlays.py',ROOT/'scripts/integrate_native_preview.py']
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);tab=browser.new_page(viewport={'width':1440,'height':1080})
    tab.goto((CACHE/'八款游戏_皮肤资源.html').as_uri());tab.locator('#query').fill('黑鸦堡垒');tab.locator('.media').click()
    actual=tab.locator('#copy-resource').evaluate('e=>({parent:e.parentElement.className,layout:getComputedStyle(e.parentElement).display,wrap:getComputedStyle(e.parentElement).flexWrap,font:getComputedStyle(e).fontSize,text:e.textContent})')
    before=tab.evaluate('JSON.parse(document.querySelector("#resource-data").textContent).records.find(r=>r.id==="last_asylum-skin-1002")')
    observation={'resource_key':before['resource_key'],'preview_label':before['image']['label'],'native_world_links':[l for l in before['links'] if l['label']=='原始世界预制体']}
    browser.close()
inspection={'references':[str(ROOT/'美术资产/原资源动态还原_接管.md'),str(ROOT/'scripts/verify_native_gallery.py')],'targets':list(map(str,targets)),
 'nodes':[{'path':'dialog/detail-body/links/copy-resource','parent_chain':['html','body','dialog#detail','div#detail-body','div.links'],'layout_owner':'existing wrapping links flex row; no layout change required','layout':actual,
           'binding_review':{'observed':observation,'problem':'Native world GIF/downloads use world root, but copy-source still takes legacy CityScene static prefab.','change':'Provide verified world asset stem for native captures; retain original configuration resource_keys separately. Non-native records keep their existing binding.'}}]}
p=FOLDER/'inspection.json';p.write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
m=FOLDER/'gui-evidence.json';ledger=json.loads(m.read_text(encoding='utf-8'));ledger['inspection']=str(p);m.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'inspection':str(p),'observed':observation},ensure_ascii=False))
