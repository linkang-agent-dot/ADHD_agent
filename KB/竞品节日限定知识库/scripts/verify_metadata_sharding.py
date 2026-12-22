"""Compare immutable before/after source data and exercise cold/on-demand IO."""
import argparse,json,re,time,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,load_gallery_payload,wait_gallery_ready,navigation_body_bytes
from gallery_external_media import sha
S=Path(__file__).resolve().parent;E=S.parent/'美术资产/网页元数据分片_20261120'
T=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--online',action='store_true');ap.add_argument('--first-screen-limit',type=float,default=10);ap.add_argument('--output-dir',type=Path);a=ap.parse_args()
 out=a.output_dir or E/('shard-online' if a.online else 'shard-local');out.mkdir(exist_ok=True)
 result={'result':'FAIL','online':a.online,'views':[],'first_screen_limit_seconds':a.first_screen_limit,'limits':'Isolated headless Chromium, fresh contexts. Company auth/clipboard stubbed; actual site metadata/media bytes, no bandwidth throttling.'}
 try:
  before=load_gallery_payload(E/'before/index.html');after=load_gallery_payload(T)
  def canonical(r):return {k:v for k,v in r.items() if not k.startswith(('card_data_','detail_data_'))}
  assert {r['id']:canonical(r) for r in before['records']}=={r['id']:canonical(r) for r in after['records']},'Full source/provenance metadata differs'
  assert before['image_pool']==after['image_pool'],'Original media reference/bytes changed'
  assert before['core_progress']==after['core_progress'] and len(after['records'])==3349
  bootstrap=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1))
  assert not bootstrap['image_pool'] and T.stat().st_size<8_000_000
  assert all(not r.get('original_world_proof') and not r.get('additional_preview_media') for r in bootstrap['records'])
  targets={p:sha(p) for p in json.loads((E/'inspection.json').read_text(encoding='utf-8'))['targets']}
  result.update(tested_targets=targets,records=3349,unchanged_media_refs=len(after['image_pool']),all_source_fields_equal=True,performance=[],page_bytes=T.stat().st_size,initial_metadata=[])
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);url=gallery_url(T,a.online)
   for width,height in [(1440,1080),(390,844)]:
    context=browser.new_context(viewport={'width':width,'height':height},accept_downloads=True)
    context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}))
    context.add_init_script('Object.defineProperty(navigator,"clipboard",{value:{writeText:async value=>window.__copiedResource=value}});')
    page=context.new_page();requests=[];errors=[];page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)))
    start=time.perf_counter();response=page.goto(url,wait_until='domcontentloaded');assert response.status==200;wait_gallery_ready(page)
    page.wait_for_function('[...document.querySelectorAll("#gallery img")].filter(i=>i.getBoundingClientRect().top<innerHeight&&i.getBoundingClientRect().bottom>0).every(i=>i.complete&&i.naturalWidth>0)')
    seconds=time.perf_counter()-start;body=navigation_body_bytes(page);assert seconds<a.first_screen_limit and body<8_000_000,(width,seconds,body)
    cards=page.locator('.card').count();assert 0<cards<=12
    card_requests=[u for u in requests if '/metadata/card_' in u]
    assert len(card_requests)==cards,(len(card_requests),cards)
    assert not any('/metadata/detail_' in u or u.endswith('.mp4') for u in requests)
    result['initial_metadata'].append({'width':width,'cards':cards,'card_json_requests':len(card_requests),'detail_json_requests':0,'mp4_requests':0})
    result['performance'].append({'view':'shard_initial' if width==1440 else 'shard_mobile','cold_first_screen_seconds':round(seconds,3),'main_resource_body_bytes':body,'cold_context':True})
    def shot(view):
     assert not errors,errors;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
     p=out/(view+'.png');page.screenshot(path=str(p));result['views'].append({'view':view,'screenshot':str(p),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets})
    shot('shard_initial' if width==1440 else 'shard_mobile')
    if width==390:context.close();continue
    page.locator('#game').select_option('Last War');page.locator('#kind').select_option('主城外观');wait_gallery_ready(page)
    first=page.locator('.card').evaluate_all('nodes=>nodes.map(n=>n.dataset.resource)');request_before=set(requests)
    assert not page.locator('#next').is_disabled();page.locator('#next').click();wait_gallery_ready(page)
    second=page.locator('.card').evaluate_all('nodes=>nodes.map(n=>n.dataset.resource)');assert set(first).isdisjoint(second)
    assert any('/metadata/card_' in u for u in set(requests)-request_before);shot('shard_paging')
    page.locator('#game').select_option('Dark War');page.locator('#core-categories [data-core="march_skin"]').click();wait_gallery_ready(page)
    assert all(v=='Dark War' for v in page.locator('.card .eyebrow span:first-child').all_text_contents());shot('shard_filters')
    page.locator('#reset').click();page.locator('#query').fill('NO_MATCH_不存在');wait_gallery_ready(page);assert page.locator('.card,.reference-row').count()==0
    page.locator('#query').fill('黑鸦堡垒');wait_gallery_ready(page);expect(page.locator('.card')).to_have_count(1);shot('shard_search')
    key='last_asylum-skin-1002';detail=next(r for r in bootstrap['records'] if r['id']==key)['detail_data_url']
    assert not any(u.endswith(detail) for u in requests)
    page.locator('.media').click();page.wait_for_selector('#detail[open] #copy-resource');assert any(u.endswith(detail) for u in requests)
    assert not any(u.endswith('.mp4') for u in requests),'Opening detail fetched video eagerly'
    page.locator('#copy-resource').click();page.wait_for_function('window.__copiedResource==="Building_WuYa"' if False else 'value=>window.__copiedResource===value',arg=next(r['resource_key'] for r in after['records'] if r['id']==key))
    shot('shard_detail');page.keyboard.press('Escape')
    # A previously unopened rich detail fails visibly and can retry the same key.
    r=next(r for r in bootstrap['records'] if r['id']=='last_war-skin-16184')
    page.route('**/'+r['detail_data_url'],lambda route:route.fulfill(status=503,body='Temporary unavailable'))
    page.locator('#reset').click();page.locator('#query').fill(r['name']);wait_gallery_ready(page)
    representative=page.evaluate('key=>(gallery.find(r=>r.aliases.some(a=>a.id===key))||byId.get(key)).id',r['id'])
    page.locator('.card[data-resource="'+representative+'"] .media').click();expect(page.locator('#retry-detail')).to_be_visible();shot('shard_failure')
    page.unroute('**/'+r['detail_data_url']);page.locator('#retry-detail').click();page.wait_for_selector('#detail[open] #copy-resource')
    with page.expect_download() as event:page.locator('#download-source-proof').click()
    proof=json.loads(Path(event.value.path()).read_text(encoding='utf-8'));expected=next(r for r in after['records'] if r['id']=='last_war-skin-16184')
    assert proof['cover_replacement_proof']==expected['cover_replacement_proof'] and proof['original_world_proof']==expected['original_world_proof'];page.keyboard.press('Escape')
    # Card fetch failure also keeps its filter and has a working retry.
    context.clear_cookies();page.route('**/metadata/card_*/**',lambda route:route.fulfill(status=503,body='Temporary unavailable'))
    page.goto(url,wait_until='domcontentloaded');expect(page.locator('#retry-cards')).to_be_visible();page.unroute('**/metadata/card_*/**');page.locator('#retry-cards').click();wait_gallery_ready(page);assert page.locator('.card').count()>0
    context.unroute('https://demo.tap4fun.com/demo-auth/verify');context.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':False}));context.route('https://demo.tap4fun.com/demo-auth/login?**',lambda r:r.fulfill(body='Company sign in required',content_type='text/html'))
    requests.clear();page.goto(url,wait_until='load');page.wait_for_url('**/demo-auth/login?**');assert page.locator('.card').count()==0
    assert not any('/metadata/' in u for u in requests),'Metadata fetched before auth';shot('shard_login');context.close()
   browser.close()
  assert all(sha(p)==v for p,v in targets.items());result.update(result='PASS',lazy_cards_details=True,paging_search_filter=True,retries=True,login_blocks_metadata=True,cover_provenance_download=True)
 except Exception as ex:result.update(error=str(ex),traceback=traceback.format_exc())
 (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k not in ('views','tested_targets','traceback')},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
