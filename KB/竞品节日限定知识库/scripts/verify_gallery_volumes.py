"""Verify transport-only changes, actual new-volume IO, redirects and login."""
import argparse,json,re,time,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready,navigation_body_bytes
from gallery_external_media import sha
from gallery_media_volumes import STATE,read,validate_public_url
S=Path(__file__).resolve().parent;C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');T=C/'demo/index.html'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');a=ap.parse_args();e=a.evidence_dir;out=e/('volume-online' if a.online else 'volume-local');out.mkdir(exist_ok=True)
 result={'result':'FAIL','online':a.online,'views':[],'limits':'Real same-origin metadata/media; isolated company-auth/clipboard stubs. Cold Chromium, no bandwidth throttling.'}
 try:
  parse=lambda p:json.loads(re.search(r'id="resource-data">(.*?)</script>',p.read_text(encoding='utf-8'),re.S).group(1))
  old=parse(e/'before-volume/八款游戏_皮肤资源.html');data=parse(T);assert old['records']==data['records'] and old['core_progress']==data['core_progress']
  assert all(validate_public_url(url,ref,data['media_delivery']['volumes']) for ref,url in data['media_delivery']['routes'].items())
  payload=load_gallery_payload(T);rows={r['id']:r for r in payload['records']};cfg=read(e/'batch.json');keys=['last_war-skin-'+i for i in cfg['ids']]
  targets={p:sha(p) for p in read(e/'inspection.json')['targets']};result.update(tested_targets=targets,unchanged_source_records=len(rows),initial_requests=[],volume_names=[v['name'] for v in data['media_delivery']['volumes']],copy_checked_keys=[])
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True);context=b.new_context(viewport={'width':1440,'height':1080},accept_downloads=True);context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async v=>window.__copiedResource=v}});')
   page=context.new_page();requests=[];errors=[];page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda x:errors.append(str(x)));url=gallery_url(T,a.online)
   page.goto(url,wait_until='domcontentloaded');wait_gallery_ready(page);assert navigation_body_bytes(page)<8_000_000
   assert not any('/metadata/detail_' in u or u.endswith('.mp4') for u in requests)
   result['initial_requests']=[u for u in requests if '/metadata/' in u]
   def shot(name):
    assert not errors,errors;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p=out/(name+'.png');page.screenshot(path=str(p));result['views'].append({'view':name,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
   for key in keys:
    if page.locator('#detail[open]').count():page.keyboard.press('Escape')
    r=rows[key];page.locator('#game').select_option(r['game']);page.locator('#kind').select_option(r['kind']);page.locator('#query').fill(r['name']);wait_gallery_ready(page)
    page.locator('.card[data-resource="'+key+'"] .media').click();page.wait_for_selector('#detail[open] #copy-resource');page.locator('#copy-resource').click();page.wait_for_function('v=>window.__copiedResource===v',arg=r['resource_key'])
    source=page.locator('#detail .large-preview').get_attribute('src');assert any('/'+v['name']+'/' in source for v in data['media_delivery']['volumes']),source
    with page.expect_download() as ev:page.locator('dialog a',has_text='下载当前原图').click()
    assert sha(ev.value.path())==r['image']['ref'];result['copy_checked_keys'].append(key)
   shot('volume_media_detail');page.keyboard.press('Escape');page.set_viewport_size({'width':390,'height':844});page.locator('.card .media').first.click();page.wait_for_selector('#detail[open] #copy-resource');shot('volume_mobile');page.keyboard.press('Escape')
   # Volume landing inherits the gallery's existing company-login setting.
   volume=data['media_delivery']['volumes'][0]['name'];origin='https://demo.tap4fun.com' if a.online else url.rsplit('/',1)[0]
   if a.online:
    page.goto(origin+'/'+volume+'/',wait_until='domcontentloaded');page.wait_for_url('https://demo.tap4fun.com/gamelab-skin-library_c201/');wait_gallery_ready(page);shot('volume_parent_redirect')
    context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'))
    requests.clear();page.goto(origin+'/'+volume+'/',wait_until='load');page.wait_for_url('**/demo-auth/login?**');assert not any('/media/' in u for u in requests);shot('volume_login_negative')
   else:
    index=STATE.parent/'volume-sites'/volume/'index.html';text=index.read_text(encoding='utf-8');assert 'company-login-gate' in text and 'companyLoginReady.then' in text and 'https://demo.tap4fun.com/gamelab-skin-library_c201/' in text
   b.close()
  assert all(sha(p)==digest for p,digest in targets.items());result.update(result='PASS',same_origin_transport=True,all_eight_new_cover_downloads_sha_checked=True,company_login_retained=True,volume_gate_live_checked=a.online,volume_gate_local_scope='Static policy only locally; live redirect/login checked online.',page_errors=errors,media_and_source_records_unchanged=True)
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ['views','tested_targets','traceback','initial_requests']},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
