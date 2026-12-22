"""Capture current gallery DOM bindings before an exact-key data attachment."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_test_support import gallery_url,wait_gallery_ready

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);args=ap.parse_args();e=args.evidence_dir
    root=Path(__file__).resolve().parent.parent;art=root/'美术资产';cache=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');p=e/'inspection.json'
    d=json.loads(p.read_text(encoding='utf-8'));cfg=json.loads((e/'batch.json').read_text(encoding='utf-8'))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080})
        context.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':True}))
        page=context.new_page();page.goto(gallery_url(cache/'demo/index.html',False));wait_gallery_ready(page)
        for selector in ['#gallery','#game','#kind','#query']:
            node=page.locator(selector).evaluate('(el)=>({tag:el.tagName,parent:el.parentElement.tagName,display:getComputedStyle(el).display,width:el.getBoundingClientRect().width,overflow:getComputedStyle(el).overflow,gridTemplateColumns:getComputedStyle(el).gridTemplateColumns})')
            d['nodes'].append({'path':selector,'parent_chain':['html','body',node['parent'],selector],'layout_owner':'Existing CSS grid/filter bindings; exact-key data attachment only.','layout':node,'binding_review':cfg['selection_note']})
        page.screenshot(path=str(e/'before-attachment-desktop.png'));browser.close()
    scripts=['appearance_gallery.html.template','core_appearance_scope.py','build_resource_hub.py','gallery_external_media.py','prepare_skin_demo.py','gallery_media_volumes.py']
    adapter={'timeline_half':'attach_lw_half_explicit_subset.py','ss_native':'attach_ss_city_explicit_batch.py'}.get(cfg.get('attach_adapter'),'attach_lw_native_explicit_batch.py')
    targets=[root/'scripts'/name for name in scripts+[adapter]]+[cache/'demo/index.html',cache/'demo/media-manifest.json',cache/'native_appearance_overlays.json',art/'八款游戏皮肤索引.json',e/'approved_scope.json',e/'keys.json']
    if cfg.get('attach_adapter')=='nova_retry':targets.append(root/'scripts/lw_nova_retry_source.py')
    if cfg.get('source_pending_admission_ids'):targets.append(root/'scripts/lw_rgb_flag_admission.py')
    if cfg.get('attach_adapter')=='ss_native':targets += [root/'scripts/build_eight_skin_catalog.py',art/'核心三类_has_dynamic_缓存扫描_20261119.json']
    state=art/'网页元数据分片_20261120/media-volumes.json'
    if state.exists():
        ledger=json.loads(state.read_text(encoding='utf-8'))
        targets += [state.parent/'volume-sites'/volume['name']/'index.html' for volume in ledger['volumes']]
    assert all(t.is_file() for t in targets)
    d['targets']=list(dict.fromkeys(str(t) for t in targets));p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'result':'PASS','live_nodes':4,'targets':len(targets),'approved_ids':cfg['ids']}))

if __name__=='__main__':main()
