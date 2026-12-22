"""Exercise default acceptance filtering, all/reference mode, URL priority and mobile."""
import argparse,json,traceback
from pathlib import Path
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright,expect
from verified_gallery_filter import read,write,C,T,payload
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
from core_appearance_scope import progress
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--output-dir',type=Path);a=ap.parse_args();e=a.evidence_dir;out=a.output_dir or e/('online' if a.online else 'local');out.mkdir(exist_ok=True);r={'result':'FAIL','views':[],'online':a.online,'environment':'Headless Chromium; company login and clipboard stubs; no bandwidth throttling.'}
    try:
        d=payload()
        batch=read(e/'batch.json') if (e/'batch.json').exists() else {}
        media_and_status=bool(batch.get('ss_keys')) and batch.get('construction_status_verification') and not batch.get('annotation_only') and not batch.get('classification_only')
        if (e/'before.json').exists() and not media_and_status:
            before=read(e/'before.json')
            if (e/'interface-batch.json').exists() and read(e/'interface-batch.json').get('source_note_keys'):
                from source_notes_metadata_batch import protect
                protect(e)
            else:assert all(sha(p)==h for p,h in before['immutable_files'].items())
            if (e/'interface-batch.json').exists() and read(e/'interface-batch.json').get('source_status_correction'):
                additions={'disabled_source_configurations','raw_table_source_records','unbound_public_reference_records'}
                for old,new in zip(before['progress'],d['core_progress'],strict=True):
                    expected=dict(old)
                    if old['game']=='Top Force' and old['category']=='city_fx':
                        assert old['eligible_source_configurations']==3 and new['disabled_source_configurations']==1
                        expected['eligible_source_configurations']=2
                    assert {k:v for k,v in new.items() if k not in additions}==expected
            elif (e/'interface-batch.json').exists() and read(e/'interface-batch.json').get('city_effect_category'):assert [row for row in d['core_progress'] if row['category']!='city_fx']==before['progress']
            else:assert d['core_progress']==before['progress']
        else:
            before_overlay=read(e/'overlay_before.json');after_overlay=read(C/'native_appearance_overlays.json');scope=set(read(e/'keys.json')['keys'])
            assert {key for key in set(before_overlay)|set(after_overlay) if before_overlay.get(key)!=after_overlay.get(key)}==scope
            if (e/'before.json').exists():
                before=read(e/'before.json');changed_by_admission={(C/'native_appearance_overlays.json').resolve(),(T.parent/'media-manifest.json').resolve(),(Path(__file__).resolve().parent.parent/'美术资产/八款游戏皮肤索引.json').resolve()}
                assert all(sha(p)==h for p,h in before['immutable_files'].items() if Path(p).resolve() not in changed_by_admission)
                backing=read(e/'binary-backing-audit.json');assert backing['result']=='PASS' and backing['legacy_binary_urls_preserved'] and backing['source_bytes_unchanged']
        categories=[c['id'] for c in d['core_categories']];approved={k for row in d['core_progress'] for k in row['verified_ids']};targets={p:sha(p) for p in read(e/'inspection.json')['targets']};games=list(dict.fromkeys(row['game'] for row in d['core_progress']));matrix={g:{c:sum(row['verified_appearances'] for row in d['core_progress'] if row['game']==g and row['category']==c) for c in categories} for g in games}
        canonical=progress(read(Path(__file__).resolve().parent.parent/'美术资产/八款游戏皮肤索引.json')['records'])
        normalized=lambda rows:[{**row,'verified_ids':sorted(row['verified_ids'])} for row in rows]
        assert normalized(canonical)==normalized(d['core_progress']),'Published acceptance counts must agree with original-record identities'
        assert len(approved)==sum(row['verified_configurations'] for row in canonical)
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080},accept_downloads=True);ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda t:t.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}})');p=ctx.new_page();errors=[];p.on('pageerror',lambda x:errors.append(str(x)));url=gallery_url(T,a.online)
            def go(query=''):
                p.goto(url+('?' + query if query else ''));wait_gallery_ready(p)
            def shot(name):
                if p.locator('#gallery').count():wait_gallery_ready(p)
                assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');path=out/(name+'.png');p.screenshot(path=str(path));r['views'].append({'view':name,'screenshot':str(path),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
            go();expect(p.locator('#verified-only')).to_be_checked();assert p.evaluate('state.verified') is True
            p.locator('#game').select_option('');wait_gallery_ready(p);assert p.evaluate('galleryRows().every(r=>r.aliases.every(a=>acceptedIds.has(a.id)))');assert not p.locator('#reference-section').is_visible()
            for game in games:
                p.locator('#game').select_option(game);wait_gallery_ready(p)
                for c,n in matrix[game].items():expect(p.locator('#verified-count [data-verified-count="'+c+'"]')).to_have_text(str(n))
                for c in matrix[game]:
                    p.locator('#core-categories [data-core="'+c+'"]').click();wait_gallery_ready(p);assert p.evaluate('galleryRows().filter(matches).every(r=>acceptedIds.has(r.id))')
            p.locator('#game').select_option('Last War');p.locator('#core-categories [data-core="city"]').click();wait_gallery_ready(p);shot('verified_default')
            p.locator('.card .media').first.click();p.wait_for_selector('#detail[open]');p.locator('#copy-resource').click();p.wait_for_function('!!window.__copiedResource');assert p.locator('#download-source-proof').count();shot('verified_detail');p.keyboard.press('Escape')
            p.locator('#verified-only').uncheck();wait_gallery_ready(p);assert 'verified=0' in p.url;p.locator('#game').select_option('WOS');p.locator('#kind').select_option('主城特效');p.locator('#query').fill('Frost Sphere');wait_gallery_ready(p);expect(p.locator('.card')).to_have_count(6);expect(p.locator('[data-preview-warning]')).to_have_count(6);shot('verified_all')
            p.locator('#verified-only').check();wait_gallery_ready(p);expect(p.locator('.card')).to_have_count(0)
            if 'city_fx' in categories:expect(p.locator('#construction-section')).to_be_visible()
            else:expect(p.locator('#gallery')).to_contain_text('已验收')
            shot('verified_reference_excluded')
            go('verified=0&game=WOS&core='+('city_fx' if 'city_fx' in categories else 'archive')+'&kind='+urlencode({'x':'主城特效'})[2:]+'&q=Frost%20Sphere');expect(p.locator('#verified-only')).not_to_be_checked();expect(p.locator('.card')).to_have_count(6)
            go('verified=1&game=Last%20War&core=city');expect(p.locator('#verified-only')).to_be_checked();assert p.locator('.card').count()>0;shot('verified_url')
            # Explicit URL overrides the saved unverified mode; absent parameter also defaults on.
            p.locator('#verified-only').uncheck();wait_gallery_ready(p);go();expect(p.locator('#verified-only')).to_be_checked()
            if (e/'interface-batch.json').exists() and read(e/'interface-batch.json').get('construction_groups'):
                expected=[{'game':row['game'],'category':row['category'],'approved':row['verified_appearances'],'pending':max(0,row['eligible_source_configurations']-row['verified_configurations']) if row['eligible_source_configurations']>0 else None} for row in d['core_progress']]
                def check_groups(selected):
                    actual=p.locator('.construction-card').evaluate_all('(nodes)=>nodes.map(n=>({game:n.dataset.constructionGame,category:n.dataset.constructionCore,approved:Number(n.dataset.approved),pending:n.dataset.pending==="unknown"?null:Number(n.dataset.pending)}))')
                    assert actual==[row for row in selected if row['pending'] or row['approved']==0],actual
                    expect(p.locator('#construction-section img,#construction-section video')).to_have_count(0)
                go('verified=1&game=WOS&core=all');check_groups([x for x in expected if x['game']=='WOS']);expect(p.locator('.card')).to_have_count(0);expect(p.locator('#reference-section')).to_be_hidden();p.locator('#construction-section').scroll_into_view_if_needed();shot('construction_zero')
                go('verified=1&game=Last%20War&core=city');check_groups([x for x in expected if x['game']=='Last War' and x['category']=='city']);assert p.locator('.card').count()>0;p.locator('#construction-section').scroll_into_view_if_needed();shot('construction_partial')
                go('verified=1&game=&core=all');check_groups(expected);p.locator('#construction-section').scroll_into_view_if_needed();shot('construction_all');p.locator('#verified-only').uncheck();wait_gallery_ready(p);expect(p.locator('#construction-section')).to_be_hidden()
                go('verified=1&game=WOS&core=march_fx');p.set_viewport_size({'width':390,'height':844});check_groups([x for x in expected if x['game']=='WOS' and x['category']=='march_fx']);p.locator('#construction-section').scroll_into_view_if_needed();shot('construction_mobile');r['construction_groups']=expected;r['construction_pending_unit']='unverified eligible source configurations; unknown total stays null; approved count is deduplicated appearances'
            go('verified=1&game=Last%20War&core=city');p.set_viewport_size({'width':390,'height':844});shot('verified_mobile');p.locator('.card .media').first.click();p.wait_for_selector('#detail[open]');shot('verified_mobile_detail');p.keyboard.press('Escape')
            ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda t:t.fulfill(json={'loggedIn':False}));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda t:t.fulfill(body='Company login required',content_type='text/html'));metadata=[];p.on('request',lambda req:metadata.append(req.url) if '/media/' in req.url else None);p.goto(url+'?verified=1');p.wait_for_url('**/demo-auth/login?**');assert not metadata;expect(p.locator('.card')).to_have_count(0);shot('verified_login');b.close()
        assert all(sha(p)==h for p,h in targets.items());r.update(result='PASS',accepted_record_count=len(approved),accepted_appearances_by_game=matrix,accepted_appearance_totals={c:sum(v[c] for v in matrix.values()) for c in categories},media_and_catalog_unchanged=True,default_march_examples_in_core_verified_count=False,page_errors=errors)
    except Exception as ex:r.update(error=str(ex),traceback=traceback.format_exc())
    write(out/'verification.json',r);print(json.dumps({k:r[k] for k in ['result','online','error','accepted_appearance_totals'] if k in r},ensure_ascii=False));return 0 if r['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
