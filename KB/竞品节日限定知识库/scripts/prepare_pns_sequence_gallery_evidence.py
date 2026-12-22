"""Inspect the existing P&S card and detail owner before replacing its icon with source playback."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
folder=ROOT/'美术资产/网页验收_P&S初始行军GIF'
targets=[ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/render_pns_default_march.py',CACHE/'native_appearance_overlays.json',CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html']
assert all(p.is_file() for p in targets)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={'width':1440,'height':1080})
    page.goto((CACHE/'八款游戏_皮肤资源.html').as_uri())
    page.locator('#game').select_option('P&S');page.locator('#kind').select_option('行军外观');page.locator('#query').fill('')
    source_index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    r=next(r for r in source_index['records'] if r['key']=='puzzles_and_survival-skin-march-1')
    default_binding={'id':r['key'],'name':r['name'],'is_default':r['is_default'],'resource_key':r['resource_keys']['model'],'image':r.get('preview_image')}
    assert default_binding['is_default'] is True and default_binding['resource_key']=='army'
    card=page.locator('.card').first
    layout=card.evaluate('e=>({parent:e.parentElement.id,columns:getComputedStyle(e.parentElement).gridTemplateColumns,fit:getComputedStyle(e.querySelector("img")).objectFit,badge:e.querySelector(".badge").textContent})')
    layout['default_binding']=default_binding;layout['current_exclusion']='allPictured currently excludes every is_default record. Permit only default march records with a multi-frame source preview; keep static defaults excluded.'
    card.locator('.media').click()
    detail=page.locator('.large-preview').evaluate('e=>({width:e.getBoundingClientRect().width,height:e.getBoundingClientRect().height,fit:getComputedStyle(e).objectFit,dialogWidth:e.closest("dialog").getBoundingClientRect().width})')
    browser.close()
inspection={'references':[str(ROOT/'美术资产/外显预览_审查合格标准.md'),str(ROOT/'scripts/verify_native_gallery.py')],'targets':list(map(str,targets)),'nodes':[{'path':'main/gallery/card[puzzles_and_survival-skin-march-1]','parent_chain':['html','body','main.shell','section#gallery','article.card','button.media'],'layout_owner':'Existing image-contained gallery grid, no layout change','layout':layout,'binding_review':'MarchModel1.worldformation=army. Replace the old selection icon only with an independently reviewed 8-frame original sprite reconstruction of a valid default two-infantry formation, 0.1s/frame. Native-client MP4 remains unavailable; no relabeling.'},{'path':'dialog/detail-body/large-preview','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'Existing contained detail preview and native resource downloads','layout':detail,'binding_review':'Preserve prior icon in archived evidence. Copy army; expose exact original atlas and prefab source URLs, bundle bytes/SHA, and limited default-infantry scope. Keep all existing LA reference videos and GIFs.'}]}
(folder/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
p=folder/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));d['inspection']=str(folder/'inspection.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'layout':layout,'detail':detail,'inspection':str(folder/'inspection.json')},ensure_ascii=False))
