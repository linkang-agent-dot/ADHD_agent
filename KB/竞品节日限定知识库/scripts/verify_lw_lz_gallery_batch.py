"""Incremental acceptance: every changed key, shared details, default accounting."""
import argparse,hashlib,json,re,time,traceback
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageFont
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha
from gallery_test_support import gallery_url
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');E=A/'网页验收_LW6与LZ轻量11_20261119';T=C/'demo/index.html'
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');a=ap.parse_args();out=E/('online' if a.online else 'local');out.mkdir(exist_ok=True)
 result={'result':'FAIL','online':a.online,'views':[],'limits':'Real same-site browser media requests, auth and clipboard isolated stubs; native resource videos are not client recordings.'}
 try:
  plan=load(E/'attachment.json');payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1));rows={r['id']:r for r in payload['records']};actions=plan['actions'];keys=plan['keys']
  targets={p:sha(p) for p in load(E/'inspection.json')['targets']};refs=set()
  assert T.stat().st_size<20_000_000 and len(actions)==21
  assert rows['last_war-skin-17001']['is_default'] and rows['last_war-skin-17001']['static_preview_review']['approved']
  old=load(E/'overlay_before.json');lzlight={r['key'] for r in actions if r['game']=='Last Z'}
  for key,r in rows.items():
   if key.startswith('lastz-skin-500') and key not in lzlight and key in old:
    assert r['image']['ref']==sha(old[key]['preview_image']['path'])
  for action in actions:
   row=rows[action['key']];assert row['image']['ref']==action['cover']['sha256'];refs.add(row['image']['ref'])
   assert 0<action['cover']['duration_ms']<=6000 and action['cover']['bytes']<=3*2**20
   if action['game']=='Last Z':
    assert row['default_acquisition'] and row['march_motion_review']==old[action['key']]['march_motion_review']
    assert any(e['id']=='lz-original-body-full-'+row['id'].rsplit('-',1)[-1] and e['sha256']==action['original']['sha256'] for e in row['additional_preview_media'])
    before_trails=[x for x in old[action['key']].get('additional_preview_media',[]) if x['id'].startswith('lz-trail-')]
    for trail in before_trails:assert any(e['id']==trail['id'] and e['sha256']==trail['sha256'] for e in row['additional_preview_media'])
   else:
    assert row['source_level']=='原主城粒子还原 GIF' and row['has_dynamic']=='是' and not row['original_client_preview']
    assert row['original_world_proof']['leader_approved'] and row['original_world_proof']['full_native_emitter_interval']
   refs.update(e['ref'] for e in row.get('additional_preview_media',[]))
  for ref in refs:assert sha(T.parent/payload['image_pool'][ref]['url'])==ref
  # First/middle contact sheet uses the actual newly bound GIFs, no surrogate UI.
  unique={x['cover']['sha256']:x for x in actions};font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
  sheet=Image.new('RGB',(1440,260*((len(unique)+3)//4)),(239,242,235));draw=ImageDraw.Draw(sheet)
  for n,row in enumerate(unique.values()):
   x=n%4*360;y=n//4*260
   with Image.open(row['cover']['path']) as im:
    for j,f in enumerate([0,im.n_frames//2]):
     im.seek(f);pic=ImageOps.contain(im.convert('RGBA'),(170,200));sheet.paste(pic,(x+j*180+(170-pic.width)//2,y+25),pic)
   draw.text((x+5,y+225),rows[row['key']]['name'][:19],fill=(20,40,35),font=font)
  contact=A/'审查接触表/20261119/LW修订6与LZ轻量11_首中帧.png';contact.parent.mkdir(exist_ok=True);sheet.save(contact)
  result.update(tested_targets=targets,keys=keys,verified_media_refs=len(refs),contact_sheet=str(contact),copy_checked_keys=[],default17001=True,default_LZ_unchanged=True)
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
   context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}});')
   page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   start=time.perf_counter();response=page.goto(gallery_url(T,a.online),wait_until='load');page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"')
   result['first_screen_seconds']=round(time.perf_counter()-start,3);assert result['first_screen_seconds']<10 and len(response.body())<20_000_000
   actual=page.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,{ref:r.image.ref,key:r.resource_key}]))',keys)
   assert actual=={k:{'ref':rows[k]['image']['ref'],'key':rows[k]['resource_key']} for k in keys}
   hashes=page.evaluate('''async refs=>{const result={};for(const ref of refs){const r=await fetch(embeddedImage(ref));if(!r.ok)throw new Error(r.status);const b=await r.arrayBuffer();result[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');}return result;}''',list(refs));assert all(k==v for k,v in hashes.items())
   def open_key(key):
    if page.locator('#detail[open]').count():page.keyboard.press('Escape')
    row=rows[key];page.locator('#game').select_option(row['game']);page.locator('#kind').select_option(row['kind']);page.locator('#query').fill(row['name'])
    rep=page.evaluate('key=>(gallery.find(r=>r.aliases.some(a=>a.id===key))||byId.get(key)).id',key)
    page.locator('.card[data-resource="'+rep+'"] .media').click();page.wait_for_selector('#detail[open] #copy-resource')
    page.locator('#copy-resource').click();page.wait_for_function('expected=>window.__copiedResource===expected',arg=row['resource_key'])
    page.wait_for_function('document.querySelector("#detail .large-preview").complete&&document.querySelector("#detail .large-preview").naturalWidth>0')
   def shot(view):
    if page.locator('#detail[open]').count() and view in ['batch_covers','batch_mobile']:page.locator('#detail').evaluate('e=>e.scrollTop=0')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');assert not errors,errors
    p=out/(view+'.png');page.screenshot(path=str(p));result['views'].append({'view':view,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
   for key in keys:
    open_key(key);result['copy_checked_keys'].append(key)
   open_key('last_war-skin-10010');expect(page.locator('#detail-body')).to_contain_text('6秒原速节选');shot('batch_covers')
   video=page.locator('[data-additional-media="lw-native-render-video-10010"]');video.locator(':scope > summary').click()
   expect(video.locator('video')).to_be_visible();video.locator('video').evaluate('v=>v.play()');page.wait_for_function('[...document.querySelectorAll("#detail-body video")].some(v=>v.currentTime>0.3)')
   assert page.locator('#show-client').count()==0;video.scroll_into_view_if_needed();shot('batch_render_video')
   open_key('lastz-skin-50003');section=page.locator('[data-additional-media="lz-original-body-full-50003"]');section.locator(':scope > summary').click();page.wait_for_function('id=>document.querySelector(`[data-additional-media="${id}"] img`)?.naturalWidth>0',arg='lz-original-body-full-50003');section.scroll_into_view_if_needed();shot('batch_details')
   with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
   assert sha(event.value.path())==rows['lastz-skin-50003']['image']['ref']
   page.keyboard.press('Escape');page.set_viewport_size({'width':390,'height':844});open_key('last_war-skin-10010');shot('batch_mobile')
   # Existing LA excerpts and snowfield defaults must survive the attachment.
   open_key('last_asylum-skin-1002');assert page.locator('#show-client').count()==1
   open_key('last_war-skin-17001');expect(page.locator('[data-dynamic-state="否"]')).to_be_visible()
   context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'))
   page.goto(gallery_url(T,a.online));page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0;shot('batch_login');browser.close()
  assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',page_errors=errors,online_check_copy=True)
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k in ['result','online','error','keys','first_screen_seconds','verified_media_refs']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
