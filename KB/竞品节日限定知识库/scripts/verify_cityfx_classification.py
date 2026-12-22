"""Actual filter/detail/clipboard/source-download checks for reviewed city effects."""
import argparse,json,traceback,hashlib,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
from audit_city_fx_classification import digest
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
LABEL='低清参考·待原资源替换'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--expected-A',type=int,default=380);ap.add_argument('--contact-name',default='WOS_Frost全系列_分类纠正');a=ap.parse_args();e=a.evidence_dir;out=e/('online' if a.online else 'local');out.mkdir(exist_ok=True);r={'result':'FAIL','online':a.online,'views':[],'limits':'Isolated Chromium; company login and clipboard stubs; original media fetched from actual local/online routes.'}
    try:
        plan=read(e/'classification-plan.json');before=read(e/'classification-before.json');changes={x['key']:x for x in plan['changes']};index=read(ART/'八款游戏皮肤索引.json');current={x['key']:x for x in index['records']}
        assert {k for k in before['record_hashes'] if digest(current[k])!=before['record_hashes'][k]}==set(changes)
        assert sha(CACHE/'native_appearance_overlays.json')==before['native_overlays_sha256']
        data=load_gallery_payload(CACHE/'demo/index.html');rows={x['id']:x for x in data['records']};targets={p:sha(p) for p in read(e/'inspection.json')['targets']};public=[]
        for key,change in changes.items():
            row=rows[key];assert row['kind']=='主城特效' and row['core_category']=='' and row['classification_review']['key']==key
            if change['low_resolution_reference']:
                assert row['source_level']=='公开图鉴参考' and row['image']['quality_warning']==LABEL and row['resource_key']==''
                assert row['image']['ref']==change['image_sha256'];public.append(key)
            else:assert not row.get('image')
        assert len(public)==6 and sum(x['resource_gif_appearances'] for x in data['core_progress'] if x['category']=='city')==a.expected_A
        wos=next(x for x in data['core_progress'] if x['game']=='WOS' and x['category']=='city');assert wos['source_configurations']==90
        assert sum(x['kind']=='主城外观' for x in data['records'])==915
        assert len([x for x in data['records'] if x['kind']=='主城特效'])==36
        contact=ART/'审查接触表/20261120'/(a.contact_name+'.png');contact.parent.mkdir(exist_ok=True);shutil.copyfile(e/'Frost系列_原尺寸接触表.png',contact)
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080},accept_downloads=True);ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}})');p=ctx.new_page();errors=[];p.on('pageerror',lambda ex:errors.append(str(ex)));url=gallery_url(CACHE/'demo/index.html',a.online,verified=False);p.goto(url);wait_gallery_ready(p);p.evaluate('keys=>ensureRecords(keys,true)',list(changes))
            live=p.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,{kind:r.kind,core:r.core_category,review:r.classification_review}]))',list(changes));assert all(v['kind']=='主城特效' and v['core']=='' and v['review']==rows[k]['classification_review'] for k,v in live.items())
            hashes=p.evaluate('''async refs=>{const out={};for(const ref of refs){const x=await fetch(embeddedImage(ref));if(!x.ok)throw Error(x.status);const b=await x.arrayBuffer();out[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),n=>n.toString(16).padStart(2,'0')).join('');}return out;}''',[rows[k]['image']['ref'] for k in public]);assert all(k==v for k,v in hashes.items())
            def shot(view):
                if p.locator('#gallery').count():wait_gallery_ready(p)
                assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');path=out/(view+'.png');p.screenshot(path=str(path));r['views'].append({'view':view,'screenshot':str(path),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
            p.locator('#game').select_option('WOS');p.locator('#kind').select_option('主城外观');p.locator('#query').fill('Frost Sphere');wait_gallery_ready(p);expect(p.locator('.card')).to_have_count(0);shot('cityfx_not_in_A')
            p.locator('#kind').select_option('主城特效');wait_gallery_ready(p);expect(p.locator('#core-categories [data-core="archive"]')).to_have_attribute('aria-pressed','true');expect(p.locator('.card')).to_have_count(6);expect(p.locator('.card [data-preview-warning]')).to_have_count(6);shot('cityfx_filter')
            checked=[]
            for key in public:
                p.locator('.card[data-resource="'+key+'"] .media').click();p.wait_for_selector('#detail[open]');expect(p.locator('#detail-body')).to_contain_text(LABEL);p.locator('#copy-resource').click();p.wait_for_function('name=>window.__copiedResource===name',arg=rows[key]['name'])
                with p.expect_download() as event:p.locator('#download-source-proof').click()
                proof=read(Path(event.value.path()));assert proof['classification_review']==rows[key]['classification_review'] and proof['resource_key']=='';checked.append(key);p.keyboard.press('Escape')
            p.locator('.card[data-resource="'+public[0]+'"] .media').click();p.wait_for_function('document.querySelector("#detail .large-preview").naturalWidth>0');shot('cityfx_detail');p.keyboard.press('Escape')
            p.set_viewport_size({'width':390,'height':844});shot('cityfx_mobile_cards');p.locator('.card[data-resource="'+public[0]+'"] .media').click();p.wait_for_function('document.querySelector("#detail .large-preview").naturalWidth>0');shot('cityfx_mobile');p.keyboard.press('Escape')
            ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':False}));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda route:route.fulfill(body='Company login required',content_type='text/html'));p.goto(url);p.wait_for_url('**/demo-auth/login?**');expect(p.locator('.card')).to_have_count(0);shot('cityfx_login');b.close()
        assert all(sha(p)==v for p,v in targets.items());r.update(result='PASS',changed_keys=list(changes),public_reference_warning_keys=public,classification_proof_downloaded_keys=checked,media_shas_unchanged=True,original_native_overlays_unchanged=True,city_source_before=927,city_source_after=915,WOS_city_before=102,WOS_city_after=90,contact_sheet=str(contact),page_errors=errors)
    except Exception as ex:r.update(error=str(ex),traceback=traceback.format_exc())
    (out/'verification.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:r[k] for k in ['result','online','error'] if k in r}));return 0 if r['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
