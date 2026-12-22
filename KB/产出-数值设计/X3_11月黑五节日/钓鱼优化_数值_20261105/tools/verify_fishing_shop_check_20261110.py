"""Scoped new supplement verification; previous simulation model stays immutable."""
from pathlib import Path
import json,hashlib,numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020';d=json.loads((OUT/'三方对标补核.json').read_text(encoding='utf-8'));model=json.loads((OUT/'反推共享预算候选.json').read_text(encoding='utf-8'));meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));checks=list(d['checks']);shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
for p,h in d['source_sha256'].items():check('frozen source '+Path(p).name,hashlib.sha256(Path(p).read_bytes()).hexdigest()==h)
check('single currency and no configuration writes',d['coin_usd']==model['coin_usd']==.048 and not d['configuration_written'])
check('correct token totals and relative amount',d['peer_token_total']==105 and np.isclose(d['old_token_excess_ratio'],130/105-1) and d['old_token_book_equivalent']==[9.6,12.8] and d['peer_token_book_equivalent']==[5.,10.])
check('old relative yields',np.isclose(d['old_book_vs_regular_token_yield_ratio'],2.56) and np.isclose(d['old_core_max_min_including_wood'],2.6666))
check('known finite basket only',np.isclose(d['priced_finite_goods_usd'],5131.4) and np.isclose(d['priced_finite_cost_usd'],3304.704) and np.isclose(d['priced_finite_basket_roi'],5131.4/3304.704))
check('infinite sink and finite pool separate',d['minute_sink_unlimited'] and d['finite_pool_coin']==120848)
check('prior emission numerical model unchanged',hashlib.sha256((OUT/'反推共享预算候选.json').read_bytes()).hexdigest()=='df6b881cfb411aa6e330f826e1516c1536b9e2f2db17d0aed6796a0ce0a0efe6')
errors=[];external=[];main=ROOT/'正式值_给98_20261109.html';solo=OUT/'统一币价与投放_单文件.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.goto(main.as_uri()+'#emission');page.reload();combined=json.loads(page.locator('#fishing-emission-budget-combined').text_content());check(str(width)+' combined binding',combined['shop_supplement']==d and combined['emission_candidate']==model);panel=page.locator('#panel-emission');h=panel.locator('h3').all_text_contents();check(str(width)+' supplement before shelf',h[0].startswith('0. 三方对标') and h[1].startswith('1. 照抄'));check(str(width)+' retired price explicitly labeled',panel.locator('table').first.locator('tr').count()==8 and '仅为作废历史' in panel.inner_text());check(str(width)+' no page overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));panel.evaluate('(e)=>scrollTo(0,e.offsetTop-75)');p=OUT/f'{width}_shop_check_main.png';page.screenshot(path=str(p));shots.append(str(p))
  page.goto(solo.as_uri());check(str(width)+' standalone data and real content',json.loads(page.locator('#fishing-shop-supplement').text_content())==d and page.locator('h2').is_visible() and '总105' in page.locator('article').inner_text());check(str(width)+' standalone fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));p=OUT/f'{width}_shop_check_standalone.png';page.screenshot(path=str(p));shots.append(str(p))
 browser.close()
check('no browser exceptions or external resources',not errors and not external)
check('current actual bytes match generated record',hashlib.sha256(main.read_bytes()).hexdigest()==meta['html_sha256'] and hashlib.sha256(solo.read_bytes()).hexdigest()==meta['standalone_sha256'])
check('canonical MD carries supplement',(OUT/'三方对标补核.md').read_text(encoding='utf-8') in (ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8'))
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256'],'candidate_model_sha256':meta['model_sha256'],'shop_check_sha256':hashlib.sha256((OUT/'三方对标补核.json').read_bytes()).hexdigest(),'simulation_recomputed':False};(OUT/'三方对标补核_核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
