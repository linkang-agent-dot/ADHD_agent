"""Incremental browser acceptance for an attached native city batch."""
import argparse,json,re,time,traceback
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha
from gallery_test_support import gallery_url
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');T=C/'demo/index.html'
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');a=ap.parse_args();E=a.evidence_dir;out=E/('online' if a.online else 'local');out.mkdir(exist_ok=True)
 result={'result':'FAIL','online':a.online,'views':[],'limits':'Isolated Chromium auth/clipboard stubs. Native resource render videos are not original client recordings; 9999s particle phase return not claimed.'}
 try:
  attached=load(E/'attachment.json');payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1));rows={r['id']:r for r in payload['records']};keys=attached['keys'];refs=set()
  targets={p:sha(p) for p in load(E/'inspection.json')['targets']};assert len(keys)==10 and T.stat().st_size<20_000_000
  for action in attached['actions']:
   r=rows[action['key']];assert r['image']['ref']==action['cover']['sha256'] and r['resource_key']==action['root']
   assert r['has_dynamic']=='是' and r['source_level']=='原主城动画与粒子还原 GIF'
   p=r['original_world_proof'];assert p['leader_approved'] and p['accepted_native_display_interval'] and sha(Path(p['source_manifest']['path']))==p['source_manifest']['sha256']
   assert p['cycle_basis']['restored_original_SimpleAnimation_count']==1 and not r['original_client_preview']
   if action['excerpt']:assert r['approved_cover_excerpt']['full_emitter_interval_detail_seconds']==action['detail']['duration_ms']/1000
   if r['id'] in ['last_war-skin-15001','last_war-skin-15002']:assert '9999' in r['image']['description'] and not p['strict_random_pixel_phase_return_asserted']
   refs.add(r['image']['ref']);refs.update(e['ref'] for e in r['additional_preview_media'])
  for ref in refs:assert sha(T.parent/payload['image_pool'][ref]['url'])==ref
  unique={x['root']:x for x in attached['actions']};font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
  sheet=Image.new('RGB',(1440,270*((len(unique)+3)//4)),(239,242,235));draw=ImageDraw.Draw(sheet)
  for n,row in enumerate(unique.values()):
   x=n%4*360;y=n//4*270
   with Image.open(row['cover']['path']) as im:
    for j,f in enumerate([0,im.n_frames//2]):
     im.seek(f);pic=ImageOps.contain(im.convert('RGBA'),(170,205));sheet.paste(pic,(x+j*180+(170-pic.width)//2,y+15),pic)
   draw.text((x+6,y+230),row['key'].rsplit('-',1)[-1]+' '+row['name'],font=font,fill=(20,40,35))
  contact=A/'审查接触表/20261119/LW第二批7外观_网页首中帧.png';sheet.save(contact)
  result.update(tested_targets=targets,keys=keys,media_refs=len(refs),copy_checked_keys=[],contact_sheet=str(contact),new_A_appearances=attached['new_appearances'])
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1080},accept_downloads=True)
   context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}});')
   page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));url=gallery_url(T,a.online)
   start=time.perf_counter();response=page.goto(url,wait_until='load');page.wait_for_function('getComputedStyle(document.documentElement).visibility==="visible"');result['first_screen_seconds']=round(time.perf_counter()-start,3)
   assert result['first_screen_seconds']<10 and len(response.body())<20_000_000
   actual=page.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,{ref:r.image.ref,key:r.resource_key}]))',keys)
   assert actual=={k:{'ref':rows[k]['image']['ref'],'key':rows[k]['resource_key']} for k in keys}
   remote=page.evaluate('''async refs=>{const out={};for(const ref of refs){const r=await fetch(embeddedImage(ref));if(!r.ok)throw new Error(r.status);const b=await r.arrayBuffer();out[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');}return out;}''',list(refs));assert all(k==v for k,v in remote.items())
   def open_key(key):
    if page.locator('#detail[open]').count():page.keyboard.press('Escape')
    r=rows[key];page.locator('#game').select_option(r['game']);page.locator('#kind').select_option(r['kind']);page.locator('#query').fill(r['name'])
    rep=page.evaluate('key=>(gallery.find(r=>r.aliases.some(a=>a.id===key))||byId.get(key)).id',key)
    page.locator('.card[data-resource="'+rep+'"] .media').click();page.wait_for_selector('#detail[open] #copy-resource')
    page.locator('#copy-resource').click();page.wait_for_function('key=>window.__copiedResource===key',arg=r['resource_key'])
    page.wait_for_function('document.querySelector("#detail .large-preview").complete&&document.querySelector("#detail .large-preview").naturalWidth>0')
    page.locator('#detail').evaluate('d=>d.scrollTop=0')
   def shot(name):
    assert not errors,errors;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    p=out/(name+'.png');page.screenshot(path=str(p));result['views'].append({'view':name,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
   for key in keys:open_key(key);result['copy_checked_keys'].append(key)
   alias_ids=page.evaluate('gallery.find(r=>r.aliases.some(a=>a.id==="last_war-skin-15001")).aliases.map(a=>a.id)');assert set(alias_ids)=={'last_war-skin-15001','last_war-skin-15002'}
   open_key('last_war-skin-10011');expect(page.locator('[data-cover-excerpt]')).to_contain_text('11.13秒');shot('city_batch_covers')
   with page.expect_download() as event:page.locator('dialog a',has_text='下载当前原图').click()
   assert sha(event.value.path())==rows['last_war-skin-10011']['image']['ref']
   video=page.locator('[data-additional-media="lw-native-display-video-10011"]');video.locator(':scope > summary').click();expect(video.locator('video')).to_be_visible();video.locator('video').evaluate('v=>v.play()');page.wait_for_function('[...document.querySelectorAll("#detail video")].some(v=>v.currentTime>0.3)');video.scroll_into_view_if_needed();shot('city_batch_video')
   open_key('last_war-skin-15001');expect(page.locator('#detail-body')).to_contain_text('9999');section=page.locator('[data-additional-media="lw-native-display-full-15001"]');section.locator(':scope > summary').click();page.wait_for_function('id=>document.querySelector(`[data-additional-media="${id}"] img`)?.naturalWidth>0',arg='lw-native-display-full-15001');section.scroll_into_view_if_needed();shot('city_batch_details')
   page.keyboard.press('Escape');page.set_viewport_size({'width':390,'height':844});open_key('last_war-skin-10011');shot('city_batch_mobile')
   # Protect the first-batch pumpkin's10-second wording under the generic label.
   open_key('last_war-skin-10010');expect(page.locator('[data-cover-excerpt]')).to_contain_text('完整10秒原发射器区间')
   context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'));page.goto(url);page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0;shot('city_batch_login');browser.close()
  assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',page_errors=errors,online_check_copy=True)
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k in ['result','online','error','media_refs','new_A_appearances','first_screen_seconds']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
