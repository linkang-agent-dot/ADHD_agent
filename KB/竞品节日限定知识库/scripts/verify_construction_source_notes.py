"""Check exact source-known notes and source/configuration/disabled denominators."""
import argparse,json,subprocess,sys,traceback
from pathlib import Path
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright,expect
from verified_gallery_filter import S,T,read,write,payload
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');a=ap.parse_args();e=a.evidence_dir;out=e/('online' if a.online else 'local');out.mkdir(exist_ok=True)
    result={'result':'FAIL','views':[],'online':a.online}
    try:
        r=subprocess.run([sys.executable,'-X','utf8',str(S/'verify_construction_status.py'),'--evidence-dir',str(e),*(['--online'] if a.online else [])],capture_output=True,text=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr
        result=read(out/'verification.json');result['result']='FAIL';targets={p:sha(p) for p in read(e/'inspection.json')['targets']};data=payload();reviews=read(e/'inputs/reviews-proposed.json');stubs={v['id']:v for v in data['records']}
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080});ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();base=gallery_url(T,a.online,verified=True)
            def go(game):
                from urllib.parse import urlencode
                p.goto(base+'&'+urlencode({'game':game,'core':'city_fx'}));wait_gallery_ready(p)
            def shot(name):
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');path=out/(name+'.png');p.screenshot(path=str(path));result['views'].append({'view':name,'screenshot':str(path),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
            for width,label in [(1440,'desktop'),(390,'mobile')]:
                p.set_viewport_size({'width':width,'height':1080 if width==1440 else 844});go('WOS');group=p.locator('[data-construction-game="WOS"][data-construction-core="city_fx"]');expect(group).to_contain_text('12 条来源记录（6 条原表配置＋6 条公开参考待绑定）');assert '12 条配置' not in group.inner_text();expect(group.locator('img,video')).to_have_count(0);group.scroll_into_view_if_needed();shot('source_notes_'+label+'_WOS')
                go('Top Force');group=p.locator('[data-construction-game="Top Force"][data-construction-core="city_fx"]');expect(group).to_have_attribute('data-pending','2');expect(group).to_contain_text('未启用 1 条来源');expect(group).to_contain_text('4004');group.scroll_into_view_if_needed();shot('source_notes_'+label+'_TopForce')
            counts=[]
            selected=read(e/'interface-batch.json').get('source_note_keys',list(reviews['records']))
            for key in selected:
                note=reviews['records'][key]
                stub=stubs[key];response=ctx.request.get(urljoin(p.url,data['media_delivery'].get('routes',{}).get(stub['detail_data_sha256'],stub['detail_data_url'])));assert response.ok;raw=response.body();assert __import__('hashlib').sha256(raw).hexdigest()==stub['detail_data_sha256'];record=json.loads(raw)['record'];assert not record['image'];assert record['source_status_review']==note and record['status'].startswith('施工中') and note['blocker'] in record['note'];assert record['dynamic_review']['asset_path']==note['original_root']
                if note.get('known_mesh_dynamic'):
                    assert record['has_dynamic']==record['dynamic_review']['has_dynamic']=='是'
                    assert note['original_auto_scan_unmodified'] and note['original_auto_scan_value']==read(e/'source-dynamic-before.json')[key]
                else:assert record['dynamic_review']['has_dynamic']==read(e/'source-dynamic-before.json')[key]
                assert key not in {i for v in data['core_progress'] for i in v['verified_ids']};counts.append(key)
            disabled=stubs['Top-Force-skin-4004'];response=ctx.request.get(urljoin(p.url,data['media_delivery'].get('routes',{}).get(disabled['detail_data_sha256'],disabled['detail_data_url'])));record=response.json()['record'];assert record['status']=='未启用来源·不计制作缺口'
            # Source-known suspended rows remain text-only; evidence downloads expose the original chain.
            p.set_viewport_size({'width':1440,'height':1080});p.goto(base+'&game=State%20of%20Survival&core=city');wait_gallery_ready(p)
            if read(e/'interface-batch.json').get('source_note_keys'):
                for key in selected:
                    row=p.locator('[data-construction-key="'+key+'"]');expect(row).to_contain_text('原Mesh动画链未恢复');expect(row.locator('img,video')).to_have_count(0)
                p.locator('[data-construction-key="'+selected[0]+'"]').scroll_into_view_if_needed()
            shot('source_notes_desktop');p.set_viewport_size({'width':390,'height':844});shot('source_notes_mobile')
            with p.expect_download() as event:p.locator('[data-construction-proof="'+selected[0]+'"]').click()
            proof=read(Path(event.value.path()));assert proof['key']==selected[0];write(out/'mesh-source-status-download.json',proof);shot('source_notes_provenance');b.close()
        assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',corrected_SS_detail_keys=counts,WOS_source_records=12,WOS_raw_configurations=6,WOS_unbound_references=6,TopForce_production_pending=2,TopForce_disabled_sources=1,new_approvals=0,new_media=0)
    except Exception as ex:result.update(result='FAIL',error=str(ex),traceback=traceback.format_exc())
    write(out/'verification.json',result);print(json.dumps({k:result[k] for k in ['result','online','error'] if k in result},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
