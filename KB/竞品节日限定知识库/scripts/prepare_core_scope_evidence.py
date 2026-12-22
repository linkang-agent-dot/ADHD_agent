"""Inspect the current game's filter, source-kind binding and shared card/detail layouts."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
folder=ROOT/'美术资产/网页验收_核心三类'
targets=[ROOT/'scripts/appearance_gallery.html.template',ROOT/'scripts/build_resource_hub.py',ROOT/'scripts/core_appearance_scope.py',ROOT/'scripts/render_la_original_spine_emote.py',CACHE/'native_appearance_overlays.json',CACHE/'八款游戏_皮肤资源.html',CACHE/'demo/index.html']
assert all(p.is_file() for p in targets)
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={'width':1440,'height':1080})
    page.goto((CACHE/'八款游戏_皮肤资源.html').as_uri(),timeout=90000)
    filters=page.locator('.filters').evaluate('e=>({parent:e.parentElement.tagName,columns:getComputedStyle(e).gridTemplateColumns,children:[...e.children].map(c=>({tag:c.tagName,id:c.querySelector("input,select")?.id||c.id}))})')
    chips=page.locator('#chips').evaluate('e=>({parent:e.parentElement.tagName,display:getComputedStyle(e).display,wrap:getComputedStyle(e).flexWrap,labels:[...e.querySelectorAll("button")].map(b=>b.textContent)})')
    page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('主城外观');page.locator('#query').fill('黑鸦堡垒')
    page.locator('.media').click();detail=page.locator('.large-preview').evaluate('e=>({fit:getComputedStyle(e).objectFit,width:e.getBoundingClientRect().width,dialogWidth:e.closest("dialog").getBoundingClientRect().width})')
    browser.close()
nodes=[{'path':'main/section[filters]','parent_chain':['html','body','main.shell','section[aria-label=筛选外显]'],'layout_owner':'Existing filter grid; new core nav and three-column progress strip sit above it and wrap/stack at 390px','layout':filters,'binding_review':'User confirmed exactly city skins/march effects/march emotes. Map source kinds in core_appearance_scope.py, keep every original record/kind intact. Exclude city aura, march appearance, drone, chat and avatar from active scope; archive access remains.'},{'path':'main/section/chips','parent_chain':['html','body','main.shell','section','div#chips'],'layout_owner':'Existing flex-wrap source-kind chips; demote to archive mode','layout':chips,'binding_review':'Separate three primary core category buttons from legacy source-kind filtering. Source 地图表情 maps to 行军表情 with source term retained. Empty source rows say 未取到, never 无此功能. Count verified motion independently from source/icon coverage.'},{'path':'dialog/detail-body/large-preview','parent_chain':['html','body','dialog#detail','div#detail-body'],'layout_owner':'Existing contained preview, source toggle and download/copy actions','layout':detail,'binding_review':'No media replacement this batch. Preserve 36 LA native MP4, four native GIF and P&S default sequence GIF in legacy march appearances. Verify both core and archive interaction routes.'}]
nodes[-1]['binding_review']='Preserve all existing MP4 and GIF media. Add eleven reviewed MapSkinInfo.type8 → MapEmoji.MapSkinInfoId/spine_prefab/animation → exact world prefab → original SkeletonBinary/atlas/texture full-cycle GIFs. Copy actual world prefab stem, never item icon or skeleton name. 2D Spine reconstruction excludes world host and Unity stencil/outline shader; source data 1.0.108, not asserted identical to live hot837. Six unnamed base emotes excluded.'
inspection={'references':[str(ROOT/'美术资产/原资源动态还原_接管.md'),str(ROOT/'scripts/verify_native_gallery.py'),str(ROOT/'美术资产/核心三类_进度矩阵_20261119.json'),str(ROOT/'美术资产/LA_行军表情_原链与候选_20261119.json')],'targets':list(map(str,targets)),'nodes':nodes}
(folder/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
p=folder/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));d['inspection']=str(folder/'inspection.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'filters':filters,'chips':chips,'detail':detail},ensure_ascii=False))
