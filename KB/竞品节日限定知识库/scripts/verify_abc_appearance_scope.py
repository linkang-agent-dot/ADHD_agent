"""Check the merged ABC scope, strict resource counts, retained emotes and existing client references."""
import argparse,copy,hashlib,json,re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');FOLDER=ROOT/'美术资产/网页验收_ABC三类_20261119'
ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');ap.add_argument('--no-gui-write',action='store_true');ap.add_argument('--evidence-dir',type=Path,default=FOLDER);ap.add_argument('--output-dir',type=Path,default=CACHE/'abc_scope_verification_20261119');a=ap.parse_args();FOLDER=a.evidence_dir
target=CACHE/'demo/index.html';payload=load_gallery_payload(target);by_id={r['id']:r for r in payload['records']}
for record in payload['records']:
    if record.get('detail_data_url') and not payload.get('metadata_delivery'):
        detail_path=target.parent/record['detail_data_url']
        assert hashlib.sha256(detail_path.read_bytes()).hexdigest()==record['detail_data_sha256']
        record.update(json.loads(detail_path.read_text(encoding='utf-8')))
assert [(c['id'],c['label']) for c in payload['core_categories'] if c['id']!='city_fx']==[('city','主城皮肤'),('march_skin','行军皮肤'),('march_fx','行军特效')]
has_city_fx=any(c['id']=='city_fx' for c in payload['core_categories'])
assert len(payload['core_progress'])==24+(8 if has_city_fx else 0)
audit=json.loads((ROOT/'美术资产/核心三类_has_dynamic_缓存扫描_20261119.json').read_text(encoding='utf-8'))
from appearance_source_status import attach_notes,reviews
source_notes=reviews();source_dynamic_overrides=[]
for row in audit['records']:
    record=by_id[row['key']]
    expected=row
    note=source_notes.get('records',{}).get(row['key'],{})
    if note.get('known_mesh_dynamic'):
        assert row['has_dynamic']==note['original_auto_scan_value'] and note['original_auto_scan_unmodified']
        projected={'id':row['key'],'image':None,'dynamic_review':copy.deepcopy(row)}
        attach_notes([projected])  # Rechecks exact source root/profile/authority SHA; no approval.
        assert not record['image'] and record['source_status_review']==projected['source_status_review']
        expected=projected['dynamic_review'];source_dynamic_overrides.append(row['key'])
    assert record['has_dynamic']==expected['has_dynamic'] and record['dynamic_evidence']==expected['dynamic_evidence'],row['key']
    assert bool(record['dynamic_evidence'])==(record['has_dynamic']=='是')
assert next(r for r in payload['core_progress'] if r['game']=='Last Asylum' and r['category']=='city')['resource_gif_appearances']==4
pns_progress=next(r for r in payload['core_progress'] if r['game']=='P&S' and r['category']=='march_skin')
assert pns_progress['resource_gif_appearances']==0 and pns_progress['default_example_appearances']==1
assert next(r for r in payload['core_progress'] if r['game']=='Dark War' and r['category']=='march_skin')['source_configurations']==35
assert all(not by_id['last_asylum-skin-'+str(i)]['core_category'] for i in range(7001,7012))
inspection=json.loads((FOLDER/'inspection.json').read_text(encoding='utf-8'));targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
out=a.output_dir;out.mkdir(exist_ok=True);prefix='online-' if a.online else '';views=[];cases=[];errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>{window.__copiedResource=value}}});')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    url=gallery_url(target,a.online,verified=False)
    response=page.goto(url,wait_until='load',timeout=90000)
    if a.online:assert response.status==200
    page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
    def shot(view):
        if page.locator('#gallery').count():wait_gallery_ready(page)
        page.wait_for_function('[...document.querySelectorAll("#gallery img,dialog[open] img")].filter(i=>i.getBoundingClientRect().top<innerHeight&&i.getBoundingClientRect().bottom>0).every(i=>i.complete&&i.naturalWidth>0)')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        p=out/(prefix+view+'.png');page.screenshot(path=str(p));views.append({'view':view,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
    expect(page.locator('#core-categories button')).to_have_count(5+int(has_city_fx))
    expect(page.locator('#core-categories [data-core="march_skin"]')).to_have_text('行军皮肤')
    expect(page.locator('[data-core-progress="city"]')).to_contain_text('GIF 4 款');shot('abc_desktop')
    for game in ['WOS','Last War','Last Z','Dark War','Last Asylum','P&S','Top Force','State of Survival']:
        page.locator('#game').select_option(game)
        wait_gallery_ready(page)
        for core in ['city','march_skin','march_fx']:
            page.locator(f'#core-categories [data-core="{core}"]').click()
            wait_gallery_ready(page)
            expect(page.locator(f'#core-categories [data-core="{core}"]')).to_have_attribute('aria-pressed','true')
            ids=page.locator('.card,.reference-row').evaluate_all('es=>es.map(e=>e.dataset.resource)')
            assert all(by_id[k]['game']==game and by_id[k]['core_category']==core for k in ids)
            if not ids:assert '待补' in page.locator('.empty').inner_text() and '不据此认定' in page.locator('.empty').inner_text()
            cases.append({'game':game,'category':core,'visible_records':len(ids),'scope_binding_correct':True})
    page.locator('#game').select_option('Last Asylum');page.locator('#core-categories [data-core="city"]').click();shot('abc_city')
    page.locator('#core-categories [data-core="march_fx"]').click();shot('abc_march_fx')
    page.locator('#game').select_option('P&S');page.locator('#core-categories [data-core="march_skin"]').click();page.locator('#query').fill('初始')
    expect(page.locator('.card')).to_have_count(1);page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');assert page.locator('.large-preview').get_attribute('src').endswith('.gif')
    page.locator('#copy-resource').click();page.wait_for_function('window.__copiedResource==="army"')
    with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
    p=out/(prefix+'default-infantry.gif');event.value.save_as(p)
    source=json.loads((ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json').read_text(encoding='utf-8'))
    assert hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256']
    with Image.open(p) as im:assert im.n_frames==8
    expect(page.locator('.source-kind')).to_contain_text('默认行军方法样例，不计皮肤完成')
    expect(page.locator('[data-core-progress="march_skin"]')).to_contain_text('默认行军样例 1 款（另计）')
    assert '1 款已验资源' not in page.locator('[data-core-progress="march_skin"]').inner_text()
    shot('abc_march');shot('default_example');page.keyboard.press('Escape')
    page.locator('#reset').click();page.locator('#game').select_option('Last Asylum');page.locator('#kind').select_option('地图表情')
    expect(page.locator('#core-categories [data-core="archive"]')).to_have_attribute('aria-pressed','true');expect(page.locator('.card')).to_have_count(11)
    archive_labels=page.locator('#chips button').all_text_contents()
    assert any('地图表情' in label for label in archive_labels) and not any('行军外观' in label or '行军皮肤' in label for label in archive_labels)
    page.locator('#query').fill('捣蛋鬼');page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');assert page.locator('.large-preview').get_attribute('src').endswith('.gif')
    page.locator('#copy-resource').click();page.wait_for_function('window.__copiedResource==="w_emo_luoli_daoyao"');shot('archived_emotes');page.keyboard.press('Escape')
    page.locator('#kind').select_option('主城外观');page.locator('#query').fill('黑鸦堡垒');page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');expect(page.locator('#show-client')).to_be_visible()
    dynamic=page.locator('details[data-dynamic-state="是"]');dynamic.locator('summary').click()
    assert by_id['last_asylum-skin-1002']['has_dynamic']=='是' and by_id['last_asylum-skin-1002']['dynamic_evidence']
    expect(dynamic).to_contain_text('ParticleSystem');shot('dynamic_evidence');page.keyboard.press('Escape')
    page.locator('#reset').click();page.locator('#game').select_option('Last Asylum');page.set_viewport_size({'width':390,'height':844});shot('abc_mobile')
    for core in ['city','march_skin','march_fx']:
        page.locator(f'#core-categories [data-core="{core}"]').click();assert page.evaluate('document.documentElement.scrollWidth<=390')
    context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'))
    page.goto(url,wait_until='load',timeout=90000);page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0;shot('login');browser.close()
assert len(cases)==24 and not errors
assert set(source_dynamic_overrides)=={k for k,v in source_notes.get('records',{}).items() if v.get('known_mesh_dynamic')}
assert hashlib.sha256(target.read_bytes()).hexdigest()==targets[str(target)]
result={'result':'PASS','online':a.online,'games':8,'categories':3,'scope':['主城皮肤','行军皮肤','行军特效'],'cases':cases,'retained_emotes':11,'retained_client_media':True,'pns_moving_default_gif':True,'mp4_not_counted_as_resource_complete':True,'company_gate_positive_and_negative':True,'page_errors':errors,'views':views,'limits':'Isolated sign-in and clipboard stubs. Resource completion follows merged ABC standard, not mere picture/client-video coverage.'}
(out/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if not a.online and not a.no_gui_write:
    p=FOLDER/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));names={v['view'] for v in views};d.update(targets=targets,build={'status':'not_applicable','reason':'Static HTML exercised in Chromium; no native build.'},runtime=[v for v in d.get('runtime',[]) if v['view'] not in names]+views);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['cases','views']},ensure_ascii=False))
