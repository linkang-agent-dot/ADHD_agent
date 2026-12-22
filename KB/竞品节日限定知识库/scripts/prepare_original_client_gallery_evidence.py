"""Observe the existing preview owner before adding original-client playback."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--aura',action='store_true');ap.add_argument('--city-extension',action='store_true');ap.add_argument('--nameplate',action='store_true');ap.add_argument('--other',action='store_true');ap.add_argument('--evidence-dir',type=Path);a=ap.parse_args()
folder=ROOT/('美术资产/网页验收_LA其它外显实拍' if a.other else '美术资产/网页验收_LA铭牌实拍' if a.nameplate else '美术资产/网页验收_LA主城扩展' if a.city_extension else '美术资产/网页验收_LA特效实拍' if a.aura else '美术资产/网页验收_原客户端实拍')
if a.evidence_dir:folder=a.evidence_dir
targets=[ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_resource_hub.py',CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html']
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1080})
    page.goto((CACHE/'八款游戏_皮肤资源.html').as_uri())
    page.locator('#query').fill('天降美食' if a.aura or a.city_extension or a.nameplate or a.other else '黑鸦堡垒');page.locator('.media').click()
    actual=page.locator('.large-preview').evaluate('e=>({parent:e.parentElement.id,width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,fit:getComputedStyle(e).objectFit,maxHeight:getComputedStyle(e).maxHeight,dialogWidth:e.closest("dialog").getBoundingClientRect().width,caption:e.nextElementSibling.textContent})')
    browser.close()
inspection={'references':[str(ROOT/'scripts/verify_native_gallery.py'),str(ROOT/'美术资产/原资源动态还原_接管.md')], 'targets':list(map(str,targets)), 'nodes':[{'path':'dialog/detail-body/large-preview','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'Existing native dialog and contained large-preview; new playback occupies the same preview slot, with explicit source toggle.','layout':actual,'binding_review':'Current image is resource reconstruction only. Keep its source, GIF, download and 22 bundle links. Add independently attributed original-client video from the original guest, selected only by a visible source toggle; never relabel resource GIF as client footage.'}]}
if a.aura:inspection['nodes'][0]['binding_review']='Aura preview currently uses a defective exporter GIF. Preserve that evidence in prior_resource_preview and its package download. Show reviewed original-client screenshot plus independently attributed continuous MP4; label the screenshot toggle as 预览截图. This establishes the native client appearance, not a repaired standalone Spine runtime.'
if a.city_extension:inspection['nodes'][0]['binding_review']='Reuse the observed portrait screenshot and MP4 source toggle for additional cities. Bind the copied world-prefab name through MapSkinInfo.model -> ModelConfigLv1.assetPath -> exact original container path. Keep prior static/export previews archived; do not claim an independently reconstructed resource cycle.'
if a.nameplate:inspection['nodes'][0]['binding_review']='Reuse the existing original-client portrait MP4 and screenshot owner for nameplates on the default church. Bind exact visible names and MapSkinInfo.mapModel UI keys, not ModelConfigLv1 or a world prefab. Label sampled motion explicitly; a continuous video does not prove that a nameplate is animated. Keep independent resource restoration gaps separate.'
if a.other:inspection['nodes'][0]['binding_review']='Reuse the existing portrait original-client preview for additional visible appearances. Chat bubbles are built-in sample text, never actual sent messages. Bind copied names to the matching MapSkinInfo fields for each kind; do not infer animation, ownership, or independently repaired resources from a video file.'
(folder/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=folder/'gui-evidence.json';ledger=json.loads(manifest.read_text(encoding='utf-8'));ledger['inspection']=str(folder/'inspection.json');manifest.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(actual,ensure_ascii=False))
