"""Exact approved PNGs: static accounting, original flags, labels, copy, downloads and auth."""
import argparse,copy,json,traceback
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
from gallery_external_media import sha,checked_media_path
from core_appearance_scope import compliant
from attach_ss_approved_observed_stills import LABEL
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';T=Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--expected-A',type=int,required=True);ap.add_argument('--contact-name',required=True);a=ap.parse_args()
    e=a.evidence_dir;out=e/('online' if a.online else 'local');out.mkdir(exist_ok=True);result={'result':'FAIL','online':a.online,'views':[],'auth_scope':'isolated company auth/clipboard stubs; no real account'}
    try:
        cfg=read(e/'batch.json');packet=read(e/'attachment.json');data=load_gallery_payload(T);rows={v['id']:v for v in data['records']};keys=packet['keys'];refs=set()
        targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
        assert all(sha(p)==h for p,h in packet['source_SHA'].items())
        assert sha(A/'核心三类_has_dynamic_缓存扫描_20261119.json')==packet['dynamic_cache_unchanged_SHA']
        assert len(keys)==cfg['expected_new_static']==packet['new_verified_static_appearances'] and packet['new_A_B_C_D']==[0,0,0,0]
        for action in packet['actions']:
            row=rows[action['key']];review=row['static_preview_review'];proof=row['original_world_proof']
            assert row['resource_key']==action['root'] and row['image']['ref']==action['cover']['sha256'] and row['image']['frames']==1
            assert row['image']['display_note']==LABEL and review['scope_label']==LABEL and review['approved'] and compliant(row)
            assert row['has_dynamic']==review['original_dynamic_scan_value']=='未确定' and review['dynamic_scan_value_preserved']
            assert proof['leader_approved'] and proof['source_flags_modified'] is False and proof['permanent_static_asserted'] is False
            wrong=copy.deepcopy(row);wrong['image']['ref']='0'*64;assert not compliant(wrong)
            refs.add(row['image']['ref']);refs.update(m['ref'] for m in row['additional_preview_media'])
        for ref in refs:assert sha(checked_media_path(T.parent,data['image_pool'][ref]['url']))==ref
        assert sum(v['resource_gif_appearances'] for v in data['core_progress'] if v['category']=='city')==a.expected_A
        assert sum(v['verified_static_appearances'] for v in data['core_progress'])==cfg['expected_static_total']
        ss=next(v for v in data['core_progress'] if v['game']=='State of Survival' and v['category']=='city')
        assert ss['verified_appearances']==cfg['expected_SS_verified'] and ss['verified_static_appearances']==18
        font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15);sheet=Image.new('RGB',(1280,330*((len(keys)+3)//4)),(240,242,237));draw=ImageDraw.Draw(sheet)
        for i,action in enumerate(packet['actions']):
            x=i%4*320;y=i//4*330
            with Image.open(action['cover']['path']) as im:
                pic=ImageOps.contain(im.convert('RGBA'),(300,270));sheet.paste(pic,(x+(320-pic.width)//2,y),pic)
            draw.text((x+5,y+274),action['key'].rsplit('-',1)[-1]+' '+action['name'][:12],font=font,fill=(20,40,35));draw.text((x+5,y+300),LABEL,font=font,fill=(100,65,20))
        contact=A/'审查接触表/20261120'/(a.contact_name+'.png');contact.parent.mkdir(parents=True,exist_ok=True);sheet.save(contact)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True);ctx=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
            ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>{window.__copiedResource=value}}});')
            page=ctx.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)));url=gallery_url(T,a.online,verified=True);response=page.goto(url);wait_gallery_ready(page)
            if a.online:assert response.status==200
            page.evaluate('keys=>ensureRecords(keys,true)',keys)
            hashes=page.evaluate('''async refs=>{let result={};for(const ref of refs){let r=await fetch(embeddedImage(ref));if(!r.ok)throw Error(r.status);let bytes=await r.arrayBuffer();result[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');}return result;}''',list(refs));assert all(k==v for k,v in hashes.items())
            def shot(name):
                assert not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                file=out/(name+'.png');page.screenshot(path=str(file));result['views'].append({'view':name,'screenshot':str(file),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
            def select(action):
                if page.locator('#detail[open]').count():page.keyboard.press('Escape')
                page.locator('#game').select_option('State of Survival');page.locator('#core-categories [data-core="city"]').click();page.locator('#query').fill(action['root']);wait_gallery_ready(page)
                card=page.locator('.card[data-resource="'+action['key']+'"]');expect(card).to_be_visible();expect(card.locator('[data-display-note="preview"]')).to_have_text(LABEL);return card
            for i,action in enumerate(packet['actions']):
                card=select(action)
                if i==0:shot('static_desktop')
                card.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.locator('#copy-resource').click();page.wait_for_function('root=>window.__copiedResource===root',arg=action['root']);page.wait_for_function('document.querySelector("#detail .large-preview")?.naturalWidth>0')
                with page.expect_download() as event:page.locator('#download-source-proof').click()
                assert read(event.value.path())['original_world_proof']==rows[action['key']]['original_world_proof']
                if i==0:shot('static_detail')
            page.keyboard.press('Escape');page.set_viewport_size({'width':390,'height':844});card=select(packet['actions'][-1]);shot('static_mobile_card');card.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');page.wait_for_function('document.querySelector("#detail .large-preview")?.naturalWidth>0');shot('static_mobile')
            ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'));page.goto(url);page.wait_for_url('**/demo-auth/login?**');expect(page.locator('.card')).to_have_count(0);shot('static_login');browser.close()
        assert all(sha(p)==digest for p,digest in targets.items())
        result.update(result='PASS',keys=keys,copy_checked_keys=keys,tested_targets=targets,media_refs=len(refs),contact_sheet=str(contact),SS_verified=ss['verified_appearances'],new_static=len(keys),static_total=cfg['expected_static_total'],dynamic_scan_unchanged=True)
    except Exception as error:result.update(error=str(error),traceback=traceback.format_exc())
    (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k in ['result','online','error','new_static','static_total']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1

if __name__=='__main__':raise SystemExit(main())
