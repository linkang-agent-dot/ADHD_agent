"""Read-only online card/detail DOM inspection before changing alias presentation."""
import argparse,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_test_support import gallery_url,wait_gallery_ready

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args()
    e=a.evidence_dir;s=Path(__file__).resolve().parent;b=s.parent/'美术资产'
    os.environ['TEMP']=os.environ['TMP']=str(e.resolve()/'browser-temp')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True);ctx=browser.new_context(viewport={'width':1440,'height':1080})
        ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
        p=ctx.new_page();p.goto(gallery_url(Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html'),True,verified=True));wait_gallery_ready(p)
        p.locator('#game').select_option('State of Survival');p.locator('#query').fill('stronghold_dress_up_2021twoyear_lv4_becca_kingdom');wait_gallery_ready(p)
        card=p.locator('.card[data-resource="State_of_Survival-skin-29200149"]');card.screenshot(path=str(e/'before-canonical149-card.png'))
        card.locator('.media').click();p.wait_for_selector('#detail[open]');p.screenshot(path=str(e/'before-canonical149-detail.png'));nodes=[]
        for selector in ['#gallery','#detail','#detail-body','#core-progress','#verified-count']:
            actual=p.locator(selector).evaluate('n=>{let c=getComputedStyle(n),parents=[],a=n;while(a){parents.unshift(a.tagName.toLowerCase()+(a.id?"#"+a.id:""));a=a.parentElement}return {parents,layout:{display:c.display,width:n.getBoundingClientRect().width,gridTemplateColumns:c.gridTemplateColumns,overflowX:c.overflowX,overflowWrap:c.overflowWrap,fontSize:c.fontSize,lineHeight:c.lineHeight}}}')
            nodes.append({'path':selector,'parent_chain':actual['parents'],'layout_owner':'Existing grid and modal source section; alias grouping and text come from the gallery template','layout':actual['layout'],
                'binding_review':'Canonical149 has one accepted card. Explicit aliases must retain distinct original roots, list numeric IDs and share one canonical card.'})
        browser.close()
    inspection={'references':[str(b/'SS原排序飞艇10_交付与接管_20261120.md'),'C:/ADHD_agent/KB/方法论/GUI开发与验收SOP.md'],
        'targets':[str(s/n) for n in ['appearance_gallery.html.template','core_appearance_scope.py','gallery_metadata_shards.py','build_resource_hub.py']], 'nodes':nodes}
    for name in ['inspection.json','alias-inspection-before.json']:(e/name).write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
    path=e/'gui-evidence.json';g=json.loads(path.read_text(encoding='utf-8-sig'));g['inspection']=str(e/'inspection.json');path.write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Actual online canonical card/detail DOM inspected; gallery source files not written')

if __name__=='__main__':main()
