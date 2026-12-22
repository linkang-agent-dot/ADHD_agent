"""Verify exact t=0 PNG admission, partial-motion label and unchanged construction rows."""
import argparse,copy,json,traceback
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha,checked_media_path
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
from core_appearance_scope import compliant,verified_motion
from attach_ss_approved_default_frame import LABEL,SOURCE_SHA
from verified_gallery_filter import A,S,T,read,write

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--expected-A',type=int,required=True);ap.add_argument('--contact-name',required=True);a=ap.parse_args();e=a.evidence_dir;out=e/('online' if a.online else 'local');out.mkdir(exist_ok=True);result={'result':'FAIL','online':a.online,'views':[]}
    try:
        cfg=read(e/'batch.json');packet=read(e/'attachment.json');action=packet['actions'][0];key=action['key'];data=load_gallery_payload(T);row=next(r for r in data['records'] if r['id']==key);targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
        assert all(sha(p)==h for p,h in packet['source_SHA'].items()) and data['construction_records']==read(e/'construction_records_before.json')
        assert not any(r['key']==key for r in data['construction_records']) and row['has_dynamic']=='是' and row['image']['frames']==1 and compliant(row) and not verified_motion(row)
        assert row['image']['display_note']==LABEL and row['static_preview_review']['approval_manifest_sha256']==SOURCE_SHA
        wrong=copy.deepcopy(row);wrong['image']['ref']='0'*64;assert not compliant(wrong)
        proof=row['original_world_proof'];assert proof['native_frame_index']==proof['native_time_seconds']==0 and proof['partial_dynamic_unrestored'] and not proof['accepted_native_display_interval'] and not proof['original_diagnostic_qualified']
        refs={row['image']['ref']}|{m['ref'] for m in row['additional_preview_media']}
        for ref in refs:assert sha(checked_media_path(T.parent,data['image_pool'][ref]['url']))==ref
        groups=data['core_progress'];ss=next(g for g in groups if g['game']=='State of Survival' and g['category']=='city');assert ss['verified_appearances']==cfg['expected_SS_verified'] and ss['verified_configurations']==cfg['expected_SS_verified_configurations']
        assert sum(g['resource_gif_appearances'] for g in groups if g['category']=='city')==a.expected_A and sum(g['verified_static_appearances'] for g in groups)==cfg['expected_static_total']
        sheet=Image.new('RGB',(500,260),(240,242,237));font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
        with Image.open(action['cover']['path']) as im:pic=im.convert('RGBA');sheet.paste(pic,(170,10),pic)
        draw=ImageDraw.Draw(sheet);draw.text((12,188),'29201564 霓虹梦园 · 原生t=0 · 159×168',font=font,fill=(20,40,35));draw.text((12,219),LABEL,font=font,fill=(110,65,20));contact=A/'审查接触表/20261120'/(a.contact_name+'.png');contact.parent.mkdir(parents=True,exist_ok=True);sheet.save(contact)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True);ctx=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True);ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}})');p=ctx.new_page();errors=[];p.on('pageerror',lambda x:errors.append(str(x)));url=gallery_url(T,a.online,verified=True);p.goto(url);wait_gallery_ready(p)
            def shot(name):
                assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');f=out/(name+'.png');p.screenshot(path=str(f));result['views'].append({'view':name,'screenshot':str(f),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
            p.locator('#game').select_option('State of Survival');p.locator('#core-categories [data-core="city"]').click();p.locator('#query').fill(action['root']);wait_gallery_ready(p);card=p.locator('.card[data-resource="'+key+'"]');expect(card).to_be_visible();expect(card.locator('[data-display-note="preview"]')).to_have_text(LABEL);expect(p.locator('#verified-only')).to_be_checked();shot('default_card')
            card.locator('.media').click();p.wait_for_selector('#detail[open] #copy-resource');p.wait_for_function('document.querySelector("#detail .large-preview")?.naturalWidth===159');assert p.locator('.large-preview').evaluate('n=>n.naturalHeight')==168;p.locator('#copy-resource').click();p.wait_for_function('root=>window.__copiedResource===root',arg=action['root'])
            with p.expect_download() as event:p.locator('#download-source-proof').click()
            assert read(Path(event.value.path()))['original_world_proof']==proof
            with p.expect_download() as event:p.locator('dialog a',has_text='下载当前原图').click()
            assert sha(Path(event.value.path()))==action['cover']['sha256'];expect(p.locator('#detail-body')).to_contain_text(LABEL);expect(p.locator('#detail-body')).to_contain_text('完整动态未通过');shot('default_detail')
            hashes=p.evaluate('''async refs=>{let out={};for(const ref of refs){let r=await fetch(embeddedImage(ref));if(!r.ok)throw Error(r.status);out[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await r.arrayBuffer())),x=>x.toString(16).padStart(2,'0')).join('');}return out;}''',list(refs));assert all(k==v for k,v in hashes.items())
            p.set_viewport_size({'width':390,'height':844});p.locator('#detail').evaluate('n=>n.scrollTop=0');shot('default_mobile');p.keyboard.press('Escape');p.locator('#query').fill('');wait_gallery_ready(p);expect(p.locator('#verified-count [data-verified-count="city"]')).to_have_text(str(cfg['expected_SS_verified']));expect(p.locator('[data-construction-key="'+key+'"]')).to_have_count(0);group=p.locator('[data-construction-game="State of Survival"][data-construction-core="city"]');expect(group).to_have_attribute('data-pending',str(ss['eligible_source_configurations']-ss['verified_configurations']));group.scroll_into_view_if_needed();shot('default_counts')
            ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company login required',content_type='text/html'));p.goto(url);p.wait_for_url('**/demo-auth/login?**');expect(p.locator('.card')).to_have_count(0);shot('default_login');browser.close()
        assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',keys=[key],copy_checked_keys=[key],new_static=1,new_GIF=0,static_total=cfg['expected_static_total'],SS_verified=ss['verified_appearances'],contact_sheet=str(contact),construction_rows_unchanged=True,original_media_bytes_unchanged=True)
    except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
    write(out/'verification.json',result);print(json.dumps({k:result[k] for k in ['result','online','error'] if k in result},ensure_ascii=False));return 0 if result['result']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
