"""Freeze the correction scope and inspect the current real gallery before rebuilding."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;plan=read(e/'classification-plan.json');keys=[r['key'] for r in plan['changes']]
    cfg={'title':'主城特效纠分类','evidence_dir':str(e),'ids':keys,'key_prefix':'','source_manifest':str(e/'classification-plan.json'),'authority_label':'LEADER_DISPATCH 2026-11-20 10:19 city effects taxonomy correction','selection_note':'WOS12条（原表6+公开6，6档），移出A归独立主城特效，非C；公开6图低清标注，媒体字节/原包ID/原字段不改。全库951条源字段与名称排查，其他游戏不因皮肤自带粒子而改归。','quality_warning_ids':[r['key'].rsplit('-',1)[-1] for r in plan['changes'] if r['low_resolution_reference']],'quality_warning_label':'低清参考·待原资源替换','expected_A':380,'expected_batches_since_full':3,'full_regression':True,'classification_only':True,'mode':'classification','verifier_script':'verify_cityfx_classification.py','contact_name':'WOS_Frost全系列_分类纠正','marker':'cityfx-classification-current','upload_archive_path':'E:/KB_归档/竞品图库_已上传tar_20261120/cityfx-classification-volume-root-20261120.tar.gz'}
    assert not (e/'batch.json').exists();write(e/'batch.json',cfg)
    scope={'result':'EXPLICIT_APPROVED_IDS','approved_keys':keys,'source_manifest_snapshot':str(e/'classification-plan.json'),'source_manifest_snapshot_SHA':sha(e/'classification-plan.json'),'authority':{'leader_dispatch':plan['authority']['path']},'authority_label':cfg['authority_label'],'quality_warning_ids':cfg['quality_warning_ids'],'selection_note':cfg['selection_note']};write(e/'approved_scope.json',scope);write(e/'keys.json',{'keys':keys,'expected_count':12,'scope_SHA':sha(e/'approved_scope.json')})
    scripts=['appearance_gallery.html.template','core_appearance_scope.py','build_eight_skin_catalog.py','build_resource_hub.py','gallery_external_media.py','gallery_metadata_shards.py','prepare_skin_demo.py','gallery_media_volumes.py','appearance_classification_reviews.py','audit_city_fx_classification.py','verify_cityfx_classification.py']
    targets=[ROOT/'scripts'/s for s in scripts]+[CACHE/'demo/index.html',CACHE/'demo/media-manifest.json',CACHE/'native_appearance_overlays.json',ART/'八款游戏皮肤索引.json',ART/'核心三类_has_dynamic_缓存扫描_20261119.json',e/'classification-plan.json',e/'approved_scope.json',e/'keys.json']
    state=ART/'网页元数据分片_20261120/media-volumes.json';ledger=read(state);targets += [state.parent/'volume-sites'/v['name']/'index.html' for v in ledger['volumes']]
    nodes=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080});ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(CACHE/'demo/index.html'));wait_gallery_ready(p)
        p.locator('#game').select_option('WOS');p.locator('#kind').select_option('主城外观');p.locator('#query').fill('Frost Sphere');wait_gallery_ready(p)
        assert p.locator('.card').count()==6
        for selector in ['#gallery','#kind','#core-categories','#detail']:
            box=p.locator(selector).evaluate('(x)=>({tag:x.tagName,parent:x.parentElement.tagName,display:getComputedStyle(x).display,width:x.getBoundingClientRect().width,overflow:getComputedStyle(x).overflow})');nodes.append({'path':selector,'parent_chain':['html','body',box['parent'],selector],'layout_owner':'Existing filter/grid/detail; reviewed metadata selects archive kind and quality badge.','layout':box,'binding_review':'Cached source City Skin/skin_type城镇 is coarse; explicit reviewed city effect projection; preserve media and source IDs.'})
        p.screenshot(path=str(e/'before-cityfx-desktop.png'));b.close()
    assert all(p.is_file() for p in targets)
    write(e/'inspection.json',{'references':[str(ART/'外显预览_审查合格标准.md'),str(e/'classification-plan.json'),str(e/'全库主城特效_排查清单.md')],'targets':[str(p) for p in targets],'nodes':nodes})
    g=read(e/'gui-evidence.json');g['inspection']=str(e/'inspection.json');write(e/'gui-evidence.json',g)
    qpath=ART/'网页接库_待接队列_20261119.json';q=read(qpath);assert q['approved_pending_keys']==0;q.update(approved_pending_keys=12,approved_pending_batches=1,approved_pending=[{'game':'WOS','keys':keys,'state':cfg['authority_label'],'scope_resolution':str(e/'approved_scope.json')}]);write(qpath,q)
    print(json.dumps({'result':'PASS','inspected_old_visible_misclassified_cards':6,'planned_changes':12,'targets':len(targets)}))
if __name__=='__main__':main()

