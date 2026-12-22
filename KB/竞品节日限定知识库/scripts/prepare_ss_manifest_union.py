"""Freeze explicitly approved rows from several SS submissions, preserving each original manifest."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
from verified_gallery_filter import read,write,R,A,S,C,T
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,required=True);a=ap.parse_args();cfg=read(a.config);e=Path(cfg['evidence_dir']);inputs=e/'inputs';inputs.mkdir(exist_ok=True);ids=cfg['ids'];assert len(ids)==len(set(ids));wanted=set(ids);rows={};sources=[]
    # Freeze the actual pre-build registry before any attachment can mutate it.
    media_before=inputs/'media-manifest-before.json';assert not media_before.exists()
    media_before.write_bytes((C/'demo/media-manifest.json').read_bytes())
    for path in cfg.pop('source_manifests'):
        selected_ids=wanted
        if isinstance(path,dict):
            selected_ids=set(path['ids']);assert selected_ids<=wanted
            if path.get('sha256'):assert sha(path['path'])==path['sha256']
            path=path['path']
        p=Path(path);raw=p.read_bytes();digest=sha(p);snap=inputs/('original_manifest_'+digest+'.json');snap.write_bytes(raw);data=json.loads(raw);assert p.read_bytes()==raw
        selected=[]
        for row in data['records']:
            if row['id'] not in selected_ids:continue
            assert row['id'] not in rows,'Ambiguous approved source revision'
            r=copy.deepcopy(row);r['source_manifest_origin']={'path':str(snap),'sha256':digest,'original_path':str(p)};rows[row['id']]=r;selected.append(row['id'])
        sources.append({'path':str(snap),'sha256':digest,'original_path':str(p),'approved_ids':selected})
    assert set(rows)==wanted and not set(cfg.get('excluded_ids',[]))&set(rows)
    union=inputs/'approved_manifest_union.json';write(union,{'schema':'explicit_ss_approved_manifest_union_v1','records':[rows[i] for i in ids],'configuration_count':len(ids),'appearance_count':len({r['source_world_key'] for r in rows.values()}),'source_manifests':sources,'scope':'Derived exact-ID union only; original manifest bytes, flags and original source media preserved.'})
    cfg['source_manifest']=str(union);write(e/'prepared-config.json',cfg)
    r=subprocess.run([sys.executable,'-X','utf8',str(S/'prepare_lw_explicit_batch.py'),'--config',str(e/'prepared-config.json')],capture_output=True,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr
    previous=read(A/'网页验收_施工中占位_20261120/inspection.json');inspection=read(e/'inspection.json')
    targets=previous['targets']+[str(S/n) for n in ['attach_ss_city_explicit_batch.py','prepare_ss_manifest_union.py','build_eight_skin_catalog.py','build_resource_hub.py','prepare_skin_demo.py','verify_lw_half_explicit_subset.py']]+[str(A/'核心三类_has_dynamic_缓存扫描_20261119.json'),str(e/'batch.json'),str(e/'approved_scope.json'),str(e/'keys.json'),str(union)]+[s['path'] for s in sources]
    from gallery_media_volumes import STATE
    state=read(STATE);targets += [str(STATE.parent/'volume-sites'/v['name']/'index.html') for v in state['volumes']]
    inspection['targets']=list(dict.fromkeys(targets));assert all(Path(p).is_file() for p in inspection['targets']);nodes=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080});ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(T,verified=True));wait_gallery_ready(p);p.locator('#game').select_option('State of Survival');wait_gallery_ready(p)
        for sel in ['#gallery','#core-progress','#verified-count','#construction-section','#detail']:
            box=p.locator(sel).evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,display:getComputedStyle(n).display,width:n.getBoundingClientRect().width,overflow:getComputedStyle(n).overflow})');nodes.append({'path':sel,'parent_chain':['html','body','main',sel],'layout_owner':'Existing responsive gallery and original-source detail; accepted and construction facets share core_progress','layout':box,'binding_review':cfg['selection_note']})
        p.screenshot(path=str(e/'before-SS-desktop.png'));b.close()
    inspection['nodes']=nodes;write(e/'inspection.json',inspection);write(e/'interface-batch.json',{'construction_groups':True})
    print(json.dumps({'result':'PASS','approved':len(rows),'frozen_source_manifests':len(sources)},ensure_ascii=False))
if __name__=='__main__':main()
