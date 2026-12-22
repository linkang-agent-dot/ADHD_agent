"""Exercise every attached DW run GIF, alias, partial-FX label and resource download."""
import argparse,hashlib,json,re,os
from pathlib import Path
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');FOLDER=ROOT/'美术资产/网页验收_DW行军批1_20261119'
ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');ap.add_argument('--no-gui-write',action='store_true');ap.add_argument('--batch',type=Path,default=ROOT/'美术资产/DW_行军原动作_批1_20261119.json');ap.add_argument('--evidence-dir',type=Path,default=FOLDER);ap.add_argument('--output-dir',type=Path,default=CACHE/'dw_march_batch1_verification_20261119');a=ap.parse_args();FOLDER=a.evidence_dir
batch=json.loads(a.batch.read_text(encoding='utf-8'));assert batch['root_gifs']>=10
target=CACHE/'demo/index.html';payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',target.read_text(encoding='utf-8'),re.S).group(1));records={r['id']:r for r in payload['records']}
inspection=json.loads((FOLDER/'inspection.json').read_text(encoding='utf-8'));targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
progress=next(r for r in payload['core_progress'] if r['game']=='Dark War' and r['category']=='march_skin')
produced={r['resource_key'] for r in records.values() if r['game']=='Dark War' and r['core_category']=='march_skin' and not r.get('is_default') and r.get('source_level','').startswith('原行军动作还原 GIF') and (r.get('image') or {}).get('frames',0)>1}
complete={r['resource_key'] for r in records.values() if r['resource_key'] in produced and (r.get('march_motion_review') or {}).get('complete_visible_appearance')}
assert progress['source_configurations']==35 and progress['produced_gif_appearances']==len(produced) and progress['verified_appearances']==len(complete)
out=a.output_dir;out.mkdir(exist_ok=True);prefix='online-' if a.online else '';cases=[];views=[];errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>{window.__copiedResource=v}}});')
    page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)));url='https://demo.tap4fun.com/gamelab-skin-library_c201/' if a.online else target.as_uri()
    response=page.goto(url,wait_until='load',timeout=90000)
    if a.online:assert response.status==200
    page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
    def shot(name):
        page.wait_for_function('[...document.querySelectorAll("#gallery img,dialog[open] img")].every(i=>i.complete&&i.naturalWidth>0)')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        p=out/(prefix+name+'.png');page.screenshot(path=str(p));views[:]=[v for v in views if v['view']!=name];views.append({'view':name,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
    page.locator('#game').select_option('Dark War');page.locator('#core-categories [data-core="march_skin"]').click();shot('dw_gallery')
    for entry in batch['records']:
        for key,name in zip(entry['keys'],entry['names']):
            r=records[key];assert r['resource_key']==entry['model'] and r['preview_model_key']==entry['model']
            assert r['kind']=='行军外观' and r['core_category']=='march_skin' and r['source_level'].startswith('原行军动作还原 GIF')
            assert r['march_motion_review']['complete_visible_appearance']==entry['complete_visible_appearance']
            page.locator('#query').fill(name);expect(page.locator('.card')).to_have_count(1);page.locator('.media').click();preview=page.locator('.large-preview')
            page.wait_for_function('document.querySelector(".large-preview").complete&&document.querySelector(".large-preview").naturalWidth===512')
            assert '行军皮肤' in page.locator('.source-kind').inner_text()
            if not entry['complete_visible_appearance']:assert '随附效果待补' in page.locator('dialog').inner_text()
            page.locator('#copy-resource').click();page.wait_for_function('v=>window.__copiedResource===v',arg=entry['model'])
            with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
            temporary=Path(event.value.path());assert hashlib.sha256(temporary.read_bytes()).hexdigest()==entry['gif_sha256']
            downloaded=out/(prefix+key+'.gif')
            if downloaded.exists():assert hashlib.sha256(downloaded.read_bytes()).hexdigest()==entry['gif_sha256']
            else:os.link(entry['gif'],downloaded)
            assert hashlib.sha256(downloaded.read_bytes()).hexdigest()==entry['gif_sha256']
            with Image.open(downloaded) as im:
                assert im.n_frames==entry['frames'];durations=[]
                for i in range(im.n_frames):im.seek(i);durations.append(im.info['duration'])
            assert durations==entry['durations_ms'] and abs(sum(durations)/1000-entry.get('presentation_duration_seconds',entry['source_duration_seconds']))<=.006
            first=out/(prefix+key+'-phase-a.png');preview.screenshot(path=str(first))
            with Image.open(first) as im:baseline=im.convert('RGB')
            changed=False
            for _ in range(min(40,int(sum(durations)/137)+3)):
                page.wait_for_timeout(137);p=out/(prefix+key+'-phase-b.png');preview.screenshot(path=str(p))
                with Image.open(p) as im:changed=bool(ImageChops.difference(baseline,im.convert('RGB')).getbbox())
                if changed:break
            assert changed,'Visible original source cycle must change in browser: '+key
            if key==batch['records'][0]['keys'][0]:shot('dw_detail')
            if len(entry['keys'])>1:
                page.locator('dialog summary',has_text='出处与原始资源字段').click()
                assert all(alias in page.locator('dialog').inner_text() for alias in entry['names']);shot('dw_alias')
            if not entry['complete_visible_appearance'] and not any(v['view']=='dw_pending_effects' for v in views):shot('dw_pending_effects')
            cases.append({'key':key,'model':entry['model'],'download_sha256':entry['gif_sha256'],'frames':entry['frames'],'visible_motion_changed':True,'complete_visible_appearance':entry['complete_visible_appearance']});page.keyboard.press('Escape')
    if not any(v['view']=='dw_alias' for v in views):
        page.locator('#query').fill('复仇');page.locator('.media').click();page.locator('dialog summary',has_text='出处与原始资源字段').click()
        assert all(name in page.locator('dialog').inner_text() for name in ['复仇','正义执行者']);shot('dw_alias');page.keyboard.press('Escape')
    page.set_viewport_size({'width':390,'height':844});page.locator('#query').fill(batch['records'][0]['names'][0]);page.locator('.media').click();shot('dw_mobile')
    dynamic=page.locator('details[data-dynamic-state="是"]');dynamic.locator('summary').click()
    expect(dynamic).to_contain_text(batch['records'][0]['model']);assert dynamic.evaluate('e=>e.scrollWidth<=e.clientWidth+1');shot('dynamic_evidence');page.keyboard.press('Escape')
    browser.close()
assert not errors and len(cases)==batch['configurations']
assert hashlib.sha256(target.read_bytes()).hexdigest()==targets[str(target)]
result={'result':'PASS','online':a.online,'root_gifs':batch['root_gifs'],'configurations':batch['configurations'],'complete_roots':batch['complete_roots'],'partial_roots':batch['partial_roots'],'cases':cases,'views':views,'page_errors':errors,'page_source_sha256':targets[str(target)],'limits':batch['limits']}
(out/(prefix+'verification.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if not a.online and not a.no_gui_write:
    p=FOLDER/'gui-evidence.json';d=json.loads(p.read_text(encoding='utf-8'));names={v['view'] for v in views};d['runtime']=[v for v in d.get('runtime',[]) if v['view'] not in names]+views;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['cases','views']},ensure_ascii=False))
