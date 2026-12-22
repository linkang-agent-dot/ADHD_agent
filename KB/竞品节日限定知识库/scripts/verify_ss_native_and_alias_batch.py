"""Reuse native acceptance for new captures, plus explicit canonical-alias interaction checks."""
import argparse,copy,json,subprocess,sys,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
from core_appearance_scope import identity,approved_image_alias
S=Path(__file__).resolve().parent;T=Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--expected-A',type=int,required=True);ap.add_argument('--contact-name',required=True);a=ap.parse_args()
    e=a.evidence_dir;out=e/('online' if a.online else 'local');out.mkdir(exist_ok=True);result={'result':'FAIL','online':a.online,'views':[]}
    try:
        packet=read(e/'attachment.json');cfg=read(e/'batch.json');native=[v for v in packet['actions'] if not v.get('is_same_image_alias')];aliases=[v for v in packet['actions'] if v.get('is_same_image_alias')]
        assert len(native)==18 and len(aliases)==9 and packet['new_A_B_C']==[18,0,0]
        child=e/'native-scope';child.mkdir(exist_ok=True);subpacket=copy.deepcopy(packet);subpacket.update(actions=native,keys=[v['key'] for v in native],approved_dispatch_count=18,attached_subset=18)
        subcfg=copy.deepcopy(cfg);subcfg['ids']=[v['key'].rsplit('-',1)[-1] for v in native]
        for name,value in [('attachment.json',subpacket),('batch.json',subcfg),('inspection.json',read(e/'inspection.json'))]:write(child/name,value)
        command=[sys.executable,'-X','utf8',str(S/'verify_lw_half_explicit_subset.py'),'--evidence-dir',str(child),'--expected-A',str(a.expected_A),'--contact-name',a.contact_name]
        if a.online:command.append('--online')
        run=subprocess.run(command,capture_output=True,encoding='utf-8',errors='replace');(out/'native-subset.log').write_text(run.stdout+'\n'+run.stderr,encoding='utf-8');assert run.returncode==0,(run.stdout+run.stderr)[-1800:]
        proof=read(child/('online' if a.online else 'local')/'verification.json');assert proof['result']=='PASS';result['views']+=proof['views']
        data=load_gallery_payload(T);rows={v['id']:v for v in data['records']};canonical_key=cfg['same_image_alias_canonical'];canonical=rows[canonical_key];keys=[v['key'] for v in aliases]
        for key in keys:
            row=rows[key];review=approved_image_alias(row);assert review and row['appearance_alias_of']==canonical_key
            assert identity(row)==identity(canonical) and row['resource_key']==row['appearance_alias_review']['original_resource_key']
            assert row['image']['ref']==canonical['image']['ref'] and row['original_world_proof']['own_capture_or_source_prefab_equivalence_asserted'] is False
            assert row['original_world_proof']['source_flags_modified'] is False
        ss=next(v for v in data['core_progress'] if v['game']=='State of Survival' and v['category']=='city')
        assert ss['verified_appearances']==cfg['expected_SS_verified'] and ss['verified_configurations']==cfg['expected_SS_verified_configurations']
        assert sum(v['resource_gif_appearances'] for v in data['core_progress'] if v['category']=='city')==a.expected_A
        targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True);ctx=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
            ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>{window.__copiedResource=value}}});')
            page=ctx.new_page();errors=[];page.on('pageerror',lambda err:errors.append(str(err)));page.goto(gallery_url(T,a.online,verified=True));wait_gallery_ready(page)
            page.evaluate('keys=>ensureRecords(keys,true)',packet['keys']+[canonical_key])
            actual=page.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,r.original_world_proof]))',packet['keys'])
            assert actual=={k:rows[k]['original_world_proof'] for k in packet['keys']}
            def shot(name):
                assert not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                path=out/(name+'.png');page.screenshot(path=str(path));result['views'].append({'view':name,'screenshot':str(path),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
            page.locator('#game').select_option('State of Survival');page.locator('#core-categories [data-core="city"]').click()
            for key in keys:
                page.locator('#query').fill(key.rsplit('-',1)[-1]);wait_gallery_ready(page)
                expect(page.locator('.card')).to_have_count(1);expect(page.locator('.card')).to_have_attribute('data-resource',canonical_key)
            card=page.locator('.card');card.scroll_into_view_if_needed();expect(card.locator('.tags')).to_contain_text('同图 10 条记录');shot('alias_card')
            card.locator('.media').click();page.wait_for_selector('#detail[open]');source_details=page.locator('#detail-body details').filter(has=page.locator('summary',has_text='出处与原始资源字段')).first;source_details.locator(':scope > summary').click()
            for key in keys:expect(page.locator('#detail-body')).to_contain_text('ID '+key.rsplit('-',1)[-1])
            source_details.locator('p.source').last.scroll_into_view_if_needed();shot('alias_detail')
            page.locator('#copy-resource').click();page.wait_for_function('root=>window.__copiedResource===root',arg=canonical['resource_key'])
            page.set_viewport_size({'width':390,'height':844});source_details.locator('p.source').last.scroll_into_view_if_needed();shot('alias_mobile')
            page.keyboard.press('Escape');page.locator('#verified-only').uncheck();wait_gallery_ready(page)
            for key in keys:
                page.locator('#query').fill(key.rsplit('-',1)[-1]);wait_gallery_ready(page);expect(page.locator('.card')).to_have_count(1);expect(page.locator('.card')).to_have_attribute('data-resource',canonical_key)
            browser.close()
        assert all(sha(p)==h for p,h in targets.items())
        result.update(result='PASS',keys=packet['keys'],copy_checked_keys=[v['key'] for v in native],alias_checked_keys=keys,
            canonical_copy_checked=canonical_key,tested_targets=targets,contact_sheet=proof['contact_sheet'],
            new_appearances=18,new_alias_configurations=9,alias_new_appearances=0,SS_verified=ss['verified_appearances'],SS_verified_configurations=ss['verified_configurations'])
    except Exception as error:result.update(error=str(error),traceback=traceback.format_exc())
    write(out/'verification.json',result);print(json.dumps({k:v for k,v in result.items() if k in ['result','online','error','new_appearances','new_alias_configurations']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
