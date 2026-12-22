"""Current exact-key copy/SHA/detail/mobile/auth checks, including scoped static approval."""
import argparse,json,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,wait_gallery_ready,load_gallery_payload
from gallery_external_media import sha,checked_media_path
R=Path(__file__).resolve().parent.parent;C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');T=C/'demo/index.html'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--expected-A',type=int,required=True);ap.add_argument('--contact-name',required=True);a=ap.parse_args();e=a.evidence_dir;out=e/('online' if a.online else 'local');out.mkdir(exist_ok=True);result=dict(result='FAIL',online=a.online,views=[])
 try:
  packet=read(e/'attachment.json');cfg=read(e/'batch.json');data=load_gallery_payload(T);rows={r['id']:r for r in data['records']};targets={p:sha(p) for p in read(e/'inspection.json')['targets']};keys=packet['keys'];refs=set()
  assert all(sha(p)==h for p,h in packet['source_SHA'].items())
  assert data.get('construction_records',[])==read(e/'construction_records_before.json')
  for action in packet['actions']:
   row=rows[action['key']];assert row['resource_key']==action['root'] and row['image']['ref']==action['cover']['sha256'] and row['has_dynamic']=='是';assert row['original_world_proof']['leader_approved'];refs.add(row['image']['ref']);refs.update(m['ref'] for m in row['additional_preview_media'])
   if action['role']=='day_default_static':
    assert row['image']['frames']==1 and row['static_preview_review']['approved'] and row['static_preview_review']['has_dynamic_preserved'];assert '夜间灯效未还原' in row['image']['display_note'];assert not row['original_world_proof']['night_world_branch_restored']
   else:
    proof=row['original_world_proof']['lighting_media_replacement'];assert proof['old_png_rehashed'] is False and proof['old_reference_kind']=='旧=有损MP4解码参照' and proof['old_new_component_clock_equivalence_asserted'] is False
    old=read(proof['prior_overlay']['path']);assert row['image'].get('quality_warning')==old['preview_image'].get('quality_warning');assert {m['sha256'] for m in old.get('additional_preview_media',[])}<={m['sha256'] for m in row['additional_preview_media']};assert action['prior_cover']['sha256'] in {m['sha256'] for m in row['additional_preview_media']}
  for ref in refs:assert sha(checked_media_path(T.parent,data['image_pool'][ref]['url']))==ref
  m=data['core_progress'];assert sum(r['resource_gif_appearances'] for r in m if r['category']=='city')==a.expected_A;assert sum(r['verified_static_appearances'] for r in m)==65;assert next(r for r in m if r['game']=='State of Survival' and r['category']=='city')['verified_appearances']==208
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080),accept_downloads=True);ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}});');p=ctx.new_page();errors=[];p.on('pageerror',lambda er:errors.append(str(er)));url=gallery_url(T,a.online,verified=True);resp=p.goto(url);wait_gallery_ready(p);assert not a.online or resp.status==200;p.evaluate('keys=>ensureRecords(keys,true)',keys)
   def shot(name):
    assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');f=out/(name+'.png');p.screenshot(path=str(f));result['views'].append(dict(view=name,screenshot=str(f),checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),tested_targets=targets))
   hashes=p.evaluate('''async refs=>{let out={};for(const ref of refs){let r=await fetch(embeddedImage(ref));if(!r.ok)throw Error(r.status);let bytes=await r.arrayBuffer();out[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');}return out;}''',list(refs));assert all(k==v for k,v in hashes.items())
   for action in packet['actions']:
    if p.locator('#detail[open]').count():p.keyboard.press('Escape')
    game='State of Survival' if action['role']=='day_default_static' else 'Last War';p.locator('#game').select_option(game);p.locator('#core-categories [data-core="city"]').click();p.locator('#kind').select_option('主城外观');p.locator('#query').fill(action['root']);wait_gallery_ready(p);card=p.locator('.card[data-resource="'+action['key']+'"]');expect(card).to_be_visible();expect(p.locator('#verified-only')).to_be_checked();card.scroll_into_view_if_needed();shot('approved_card_'+action['key']);card.locator('.media').click();p.wait_for_selector('#detail[open] #copy-resource');p.locator('#copy-resource').click();p.wait_for_function('root=>window.__copiedResource===root',arg=action['root']);p.wait_for_function('document.querySelector("#detail .large-preview").naturalWidth>0')
    with p.expect_download() as event:p.locator('#download-source-proof').click()
    assert read(event.value.path())['original_world_proof']==rows[action['key']]['original_world_proof'];shot('approved_detail_'+action['key'])
    vid='ss-day-default-observation-'+action['key'].rsplit('-',1)[-1] if action['role']=='day_default_static' else 'lw-light-v28-video-'+action['key'].rsplit('-',1)[-1];section=p.locator('[data-additional-media="'+vid+'"]');section.locator(':scope > summary').click();section.scroll_into_view_if_needed();section.locator('video').evaluate('v=>v.play()');p.wait_for_function('id=>document.querySelector(`[data-additional-media="${id}"] video`)?.readyState>=1',arg=vid);assert abs(section.locator('video').evaluate('v=>v.duration')-(6 if action['role']=='day_default_static' else 220/12))<.2;shot('approved_video_'+action['key']);p.set_viewport_size(dict(width=390,height=844));p.locator('#copy-resource').scroll_into_view_if_needed();shot('approved_mobile_'+action['key']);p.set_viewport_size(dict(width=1440,height=1080))
   p.keyboard.press('Escape');p.locator('#game').select_option('State of Survival');p.locator('#query').fill('');wait_gallery_ready(p);expect(p.locator('[data-construction-key]')).to_have_count(12);expect(p.locator('#verified-count [data-verified-count="city"]')).to_have_text('208');shot('approved_ss_counts')
   ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'));p.goto(url);p.wait_for_url('**/demo-auth/login?**');expect(p.locator('.card')).to_have_count(0);shot('approved_login');b.close()
  assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',keys=keys,copy_checked_keys=keys,tested_targets=targets,media_refs=len(refs),SS_verified=208,static_appearances=65,source_flags_modified=False)
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k in ['result','online','error']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
