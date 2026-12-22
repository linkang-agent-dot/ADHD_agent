"""Check approved same-ID media replacements, history links and first qualified D FX."""
import argparse,json,traceback
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright,expect
from gallery_external_media import sha,checked_media_path
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');T=C/'demo/index.html'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--expected-A',type=int,default=473);ap.add_argument('--contact-name',default='LW修复10_D特效10_首中帧');args=ap.parse_args();e=args.evidence_dir;out=e/('online' if args.online else 'local');out.mkdir(exist_ok=True)
 result={'result':'FAIL','online':args.online,'views':[],'auth_scope':'isolated company-login/clipboard stubs; no real account'}
 try:
  cfg=read(e/'batch.json');packet=read(e/'attachment.json');data=load_gallery_payload(T);rows={r['id']:r for r in data['records']};actions=packet['actions'];keys=packet['keys'];assert len(keys)==len(actions)==packet['attached_subset']
  expected_replacements=cfg.get('expected_replacements',10);new_D=cfg.get('expected_new_D',10);expected_D=cfg.get('expected_D',10)
  targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
  assert all(sha(p)==h for p,h in packet['source_SHA'].items()),'Frozen source version changed'
  refs=set();replacements=[];dkeys=[]
  for action in actions:
   key=action['key'];r=rows[key];assert r['image']['ref']==action['cover']['sha256'] and r['resource_key']==action['root']
   assert r['has_dynamic']=='是' and r['original_world_proof']['leader_approved'] and r['original_world_proof']['accepted_native_display_interval']
   assert (r['image'].get('quality_warning') or '')==(action['quality_warning'] or '')
   assert action['cover']['duration_ms']<=6000 and action['cover']['bytes']<=3*2**20
   branch='lighting_media_replacement' if action['role']=='lighting_replacement' else 'city_fx_default_host'
   proof=r['original_world_proof'][branch]
   for k,v in action['source_proof'].items():assert proof[k]==v,(key,k)
   if action['role']=='lighting_replacement':
    replacements.append(key);assert r['kind']=='主城外观' and r['core_category']=='city'
    old=read(proof['prior_overlay']['path']);assert sha(proof['prior_overlay']['path'])==proof['prior_overlay']['sha256']
    for field in ['label','quality_warning','display_note','binding']:
     if field=='quality_warning' and proof.get('approved_preview_warning_addition'):
      addition=proof['approved_preview_warning_addition'];assert not old['preview_image'].get(field) and addition['previous']==old['preview_image'].get(field) and r['image'][field]==addition['value']=='主体偏小·待重取景'
      continue
     assert r['image'].get(field)==old['preview_image'].get(field),(key,field)
    media={v['id']:v for v in r['additional_preview_media']}
    for prior in action['prior_media']:
     assert media[prior['id']]['sha256']==prior['sha256'] and '历史留档' in media[prior['id']]['label']
    assert media[action.get('history_cover_id','lw-light-history-cover-'+key.rsplit('-',1)[-1])]['sha256']==action['prior_cover']['sha256']
    if action['detail']:assert media[action['full_media_id']]['sha256']==action['detail']['sha256']
    else:assert proof['full_GIF_not_delivered'] and proof['new_full'] is None and action['full_media_id']==action['video_media_id'] and media[action['video_media_id']]['sha256']==action['video']['sha256']
   else:
    dkeys.append(key);assert r['kind']=='主城特效' and r['core_category']=='city_fx'
    assert proof['default_host_visual_child']=='ModelGo/Normal' and proof['client_equipment_logic_verified'] is False
    assert '非原客户端装备实拍' in r['image']['display_note']
   refs.add(r['image']['ref']);refs.update(v['ref'] for v in r['additional_preview_media'])
  assert len(replacements)==expected_replacements and len(dkeys)==new_D
  for ref in refs:assert sha(checked_media_path(T.parent,data['image_pool'][ref]['url']))==ref
  totals={cat:sum(v['resource_gif_appearances'] for v in data['core_progress'] if v['category']==cat) for cat in ['city','march_skin','march_fx','city_fx']};assert totals==dict(city=args.expected_A,march_skin=14,march_fx=0,city_fx=expected_D)
  contacts=e/'contacts';contacts.mkdir(exist_ok=True);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
  for role in sorted({v['role'] for v in actions}):
   selected=[v for v in actions if v['role']==role];sheet=Image.new('RGB',(1440,280*((len(selected)+3)//4)),(239,242,235));draw=ImageDraw.Draw(sheet)
   for n,action in enumerate(selected):
    x=n%4*360;y=n//4*280
    with Image.open(action['cover']['path']) as im:
     for j,f in enumerate([0,im.n_frames//2]):
      im.seek(f);pic=ImageOps.contain(im.convert('RGBA'),(170,210));sheet.paste(pic,(x+j*180+(170-pic.width)//2,y+10),pic)
    draw.text((x+5,y+226),action['key'].rsplit('-',1)[-1]+' '+action['name'][:18],font=font,fill=(20,40,35))
    if action['quality_warning']:draw.text((x+5,y+251),action['quality_warning'],font=font,fill=(145,75,15))
   sheet.save(contacts/(role+'_首中帧.png'))
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080},accept_downloads=True);ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':True}));ctx.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}});');p=ctx.new_page();errors=[];p.on('pageerror',lambda err:errors.append(str(err)));url=gallery_url(T,args.online,verified=True);response=p.goto(url,wait_until='load');wait_gallery_ready(p)
   if args.online:assert response.status==200
   p.evaluate('keys=>ensureRecords(keys,true)',keys)
   live=p.evaluate('keys=>Object.fromEntries(data.records.filter(r=>keys.includes(r.id)).map(r=>[r.id,{ref:r.image.ref,proof:r.original_world_proof,warning:r.image.quality_warning||""}]))',keys)
   assert live=={k:dict(ref=rows[k]['image']['ref'],proof=rows[k]['original_world_proof'],warning=rows[k]['image'].get('quality_warning') or '') for k in keys}
   hashes=p.evaluate('''async refs=>{const out={};for(const ref of refs){const r=await fetch(embeddedImage(ref));if(!r.ok)throw new Error(r.status);const b=await r.arrayBuffer();out[ref]=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');}return out;}''',list(refs));assert all(k==v for k,v in hashes.items())
   def shot(name):
    assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');path=out/(name+'.png');p.screenshot(path=str(path));result['views'].append(dict(view=name,screenshot=str(path),checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),tested_targets=targets))
   def open_action(action):
    if p.locator('#detail[open]').count():p.keyboard.press('Escape')
    p.locator('#game').select_option('Last War');p.locator('#core-categories [data-core="'+('city' if action['role']=='lighting_replacement' else 'city_fx')+'"]').click();p.locator('#kind').select_option('主城外观' if action['role']=='lighting_replacement' else '主城特效');p.locator('#query').fill(action['root']);wait_gallery_ready(p)
    card=p.locator('.card[data-resource="'+action['key']+'"]');expect(card).to_be_visible()
    if action['quality_warning']:expect(card.locator('[data-preview-warning]')).to_have_text(action['quality_warning'])
    card.locator('.media').click();p.wait_for_selector('#detail[open] #copy-resource');p.locator('#copy-resource').click();p.wait_for_function('root=>window.__copiedResource===root',arg=action['root']);p.wait_for_function('document.querySelector("#detail .large-preview").naturalWidth>0')
   copied=[]
   for action in actions:
    open_action(action);copied.append(action['key'])
    with p.expect_download() as event:p.locator('#download-source-proof').click()
    assert read(event.value.path())['original_world_proof']==rows[action['key']]['original_world_proof']
   first=actions[0];open_action(first);shot('mixed_detail')
   if replacements:
    history=p.locator('[data-additional-media="'+first.get('history_cover_id','lw-light-history-cover-'+first['key'].rsplit('-',1)[-1])+'"]');history.locator(':scope > summary').click();history.scroll_into_view_if_needed();p.wait_for_function('id=>document.querySelector(`[data-additional-media="${id}"] img`)?.naturalWidth>0',arg=first.get('history_cover_id','lw-light-history-cover-'+first['key'].rsplit('-',1)[-1]));shot('replacement_history')
   p.keyboard.press('Escape');p.locator('#query').fill('');p.locator('#kind').select_option('主城特效');p.locator('#core-categories [data-core="city_fx"]').click();wait_gallery_ready(p);expect(p.locator('#verified-only')).to_be_checked();expect(p.locator('#verified-count [data-verified-count="city_fx"]')).to_have_text(str(expected_D));expect(p.locator('.card')).to_have_count(expected_D);p.locator('#core-categories').scroll_into_view_if_needed();shot('d_first_10');shot('mixed_desktop')
   fx=next((v for v in actions if v['role']=='city_fx_new'),first);open_action(fx)
   video_id=fx['full_media_id'] if fx['role']=='city_fx_new' else fx.get('video_media_id','lw-light-v28-video-'+fx['key'].rsplit('-',1)[-1])
   section=p.locator('[data-additional-media="'+video_id+'"]');section.locator(':scope > summary').click();section.scroll_into_view_if_needed();video=section.locator('video');video.evaluate('v=>v.play()')
   p.wait_for_function('id=>document.querySelector(`[data-additional-media="${id}"] video`)?.readyState>=1',arg=video_id);assert abs(video.evaluate('v=>v.duration')-fx['full_seconds'])<0.2
   p.keyboard.press('Escape');p.set_viewport_size({'width':390,'height':844});open_action(fx);shot('mixed_mobile')
   if replacements:open_action(next(v for v in actions if v['role']=='lighting_replacement'));shot('replacement_mobile')
   ctx.unroute('https://demo.tap4fun.com/demo-auth/verify');ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda route:route.fulfill(json={'loggedIn':False}));ctx.route('https://demo.tap4fun.com/demo-auth/login?**',lambda route:route.fulfill(body='Company sign in required',content_type='text/html'));p.goto(url);p.wait_for_url('**/demo-auth/login?**');expect(p.locator('.card')).to_have_count(0);shot('mixed_login');b.close()
  assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',tested_targets=targets,keys=keys,copy_checked_keys=copied,replacement_count=expected_replacements,new_D=new_D,qualified_D=expected_D,resource_gif_totals=totals,source_versions_preserved=True,history_media_preserved=True,media_refs=len(refs),contacts=list(map(str,contacts.glob('*.png'))))
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k in ['result','online','replacement_count','new_D','error']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
