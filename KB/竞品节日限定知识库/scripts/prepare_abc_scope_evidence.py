"""Inspect existing category/layout bindings before applying the merged ABC instruction."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--folder',type=Path,default=ROOT/'美术资产/网页验收_ABC三类_20261119');ap.add_argument('--batch',type=Path,action='append',default=[]);a=ap.parse_args();folder=a.folder
targets=[ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/core_appearance_scope.py',CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html']
if a.batch:targets+=[CACHE/'native_appearance_overlays.json',*a.batch]
assert all(p.is_file() for p in targets)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={'width':1440,'height':1080})
    page.goto((CACHE/'八款游戏_皮肤资源.html').as_uri(),timeout=90000)
    nav=page.locator('#core-categories').evaluate('e=>({parent:e.parentElement.tagName,display:getComputedStyle(e).display,wrap:getComputedStyle(e).flexWrap,labels:[...e.querySelectorAll("button")].map(b=>b.textContent)})')
    progress=page.locator('#core-progress').evaluate('e=>({parent:e.parentElement.tagName,columns:getComputedStyle(e).gridTemplateColumns,content:e.innerText})')
    page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('主城外观');page.locator('#query').fill('黑鸦堡垒');page.locator('.media').click()
    detail=page.locator('.large-preview').evaluate('e=>({fit:getComputedStyle(e).objectFit,width:e.getBoundingClientRect().width,parent:e.parentElement.className})')
    march_detail=None
    if a.batch:
        page.keyboard.press('Escape');page.locator('#game').select_option('Dark War');page.locator('#kind').select_option('行军外观');page.locator('#query').fill('猎天战鹰');page.locator('.media').click()
        march_detail=page.locator('.large-preview').evaluate('e=>({fit:getComputedStyle(e).objectFit,width:e.getBoundingClientRect().width,sourceSize:[e.naturalWidth,e.naturalHeight],parent:e.parentElement.className})')
    browser.close()
nodes=[{'path':'main/core-categories','parent_chain':['html','body','main.shell','nav#core-categories'],'layout_owner':'Existing flex-wrap category nav; preserve desktop/390px layout','layout':nav,'binding_review':'Merged manual file supersedes queued10:00 instruction: A city, B march skins, C march effects. Source行军外观→march_skin; 地图表情→archive. Preserve all existing records/media.'},{'path':'main/core-progress','parent_chain':['html','body','main.shell','section#core-progress'],'layout_owner':'Existing three-column grid; one-column on mobile','layout':progress,'binding_review':'MP4 is supplementary, not compliant GIF. Count original-resource GIFs separately; city static acceptance needs explicit has_dynamic=否 and approved image, never infer from missing animation. March effects need moving-unit host proof; no icon or isolated effect counted.'},{'path':'dialog/detail-body/large-preview','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'Existing contained preview/download/copy component, no media replacement','layout':detail,'binding_review':'Preserve36 MP4,16 GIF/1020frames. Existing11 map emotes stay in archive, P&S default two-infantry original8frames enters B march skins. No new original client capture.'}]
inspection={'references':[str(ROOT/'美术资产/外显预览_审查合格标准.md'),str(ROOT/'美术资产/原资源动态还原_接管.md'),r'C:\ADHD_agent\CodexDispatch\drafts\20261119_01a1ef08_合并口径_请手动贴.md'],'targets':list(map(str,targets)),'nodes':nodes}
if a.batch:
    inspection['references']+=list(map(str,a.batch))
    nodes.append({'path':'dialog/detail-body/large-preview[DW]','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'Same contained card/detail component, original world thumbnail upgraded to original run GIF','layout':march_detail,'binding_review':'Exact decoration.model_world → original prefab SimpleAnimation.run PPtr → clip/Avatar → exported world model; frozen file hashes and source rest-basis fit. Preserve same-world aliases, copy world root, never icon. Distinguish produced source GIFs from complete appearance acceptance: active missing particle effects and known missing body renderers stay pending. Old static preview retained in prior_resource_preview.'})
(folder/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
p=folder/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));d['inspection']=str(folder/'inspection.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'nav':nav,'progress':progress,'detail':detail},ensure_ascii=False))
