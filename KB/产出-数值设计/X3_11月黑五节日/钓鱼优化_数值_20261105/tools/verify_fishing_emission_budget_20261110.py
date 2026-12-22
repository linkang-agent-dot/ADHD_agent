"""Independent arithmetic replay and browser acceptance for the 20:20 candidate."""
from pathlib import Path
import json,hashlib,numpy as np,shutil
from playwright.sync_api import sync_playwright
from fishing_box_reference_20261109 import reference
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020';d=json.loads((OUT/'反推共享预算候选.json').read_text(encoding='utf-8'));a=np.load(OUT/'反推共享预算总账.npz');meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
basepath=Path(d['basis_path']);base=json.loads(basepath.read_text(encoding='utf-8'));check('authoritative basis immutable',hashlib.sha256(basepath.read_bytes()).hexdigest()==d['basis_sha256']);check('one price and proposal only',d['coin_usd']==.048 and d['coin_gems']==24 and not d['configuration_written']);check('BP free65 paid direct0',sum(d['free_bp_by_level'])==d['free_bp_coin']==65 and d['paid_bp_direct_coin']==0)
for z,src in zip(d['shop'],base['shop_base']):
 check('copied store '+src['source'],all(z[k]==src[k] for k in ['source','item','quantity','price','limit']) and np.isclose(z['cost_usd'],z['price']*.048) and (z['roi'] is None if z['goods_usd'] is None else np.isclose(z['roi'],z['goods_usd']/z['cost_usd'])))
f=a['reference_medals_by_cash'];g=a['cumulative_coins_by_cash'];check('39 monotone cumulative stages',np.all(np.diff(g)>=0) and len(d['cumulative_schedule'])==39 and sum(x['increment_coin'] for x in d['cumulative_schedule'])==g[-1]);expected=np.maximum.accumulate(np.maximum(0,np.rint(f-f[0]-.7*np.arange(len(f))/100)).astype(np.int64));check('same budget inversion, no negative/repeated total grants',np.array_equal(g,expected))
for st in d['cumulative_schedule']:
 c=st['cash_cents'];check('peer milestone '+str(c),np.isclose(f[c],reference(c)['medals']) and np.isclose(f[c-1],reference(c-1)['medals']))
count=0
for k,z in d['cases'].items():
 raw=a[k+'__raw_coin'].astype(np.int64);game=(raw*100)//10000;lev=a[k+'__bp_level'];bp=3*np.minimum(lev,19)+8*(lev>=20);cash=a[k+'__cash_cents'].astype(int);charge=g[cash];total=game+bp+charge;count+=len(raw)
 check(k+' exact separate grant ledger',np.array_equal(game,a[k+'__game']) and np.array_equal(bp,a[k+'__bp']) and np.array_equal(charge,a[k+'__charge']) and np.array_equal(total,a[k+'__coin']))
 check(k+' reported mean currency ROI',np.isclose(total.mean(),z['new_coin']) and np.isclose(total.mean()*.048,z['new_value_usd']) and np.isclose(total.mean()/f[cash].mean()-1,z['relative_error']))
 check(k+' no hidden cash or overfitting by SKU',np.isclose(cash.mean()/100,z['cash']) and np.isclose(sum(x['cents']/100*q for x,q in zip(base['basis']['catalog'],z['purchases'])),z['cash']) and abs(z['relative_error'])<.05)
check('70 paths 24320 players',len(d['cases'])==70 and count==24320)
for row in d['historical_dollar_corrections']:check('old USD correction '+row['path'],np.isclose(row['corrected_same_old_quantity_total_usd'],row['old_total_usd']*.048/.03264) and np.isclose(row['corrected_same_old_quantity_usd_per_fish'],row['old_usd_per_fish']*.048/.03264))
marks=json.loads((OUT/'旧稿作废标记.json').read_text(encoding='utf-8'));check('identified stale deliverables visibly retired',len(marks)>=8 and all('本文件已作废' in Path(x['path']).read_text(encoding='utf-8') for x in marks))
errors=[];external=[];path=ROOT/'正式值_给98_20261109.html';solo=OUT/'统一币价与投放_单文件.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.goto(path.as_uri());combined=json.loads(page.locator('#fishing-emission-budget-combined').text_content());check(str(width)+' current candidate embedded',combined['emission_candidate']==d and combined['basis']==base);check(str(width)+' store follows currency',meta['panels'][:2]==['basis','emission'] and '$0.03264' not in page.locator('#panel-basis').inner_text())
  for key in meta['panels']:
   page.locator('#tab-'+key).click();check(str(width)+' '+key+' fits and selected',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('[role=tabpanel]:visible').count()==1)
  page.goto(path.as_uri()+'#emission');page.locator('#panel-emission').evaluate('(e)=>scrollTo(0,e.offsetTop-75)');check(str(width)+' current copied store content',page.locator('#panel-emission table').count()>=6 and page.locator('#panel-emission h2').is_visible());shot=OUT/f'{width}_main_current.png';page.screenshot(path=str(shot));shots.append(str(shot));page.locator('#panel-emission summary').click();check(str(width)+' full39 schedule',page.locator('#panel-emission details tr').count()==40)
  page.locator('#tab-emission').focus();page.keyboard.press('ArrowRight');check(str(width)+' keyboard',page.locator('#panel-diff').is_visible())
  page.goto(solo.as_uri());check(str(width)+' standalone model and body',json.loads(page.locator('#fishing-emission-budget-model').text_content())==d and page.locator('h2').is_visible() and page.locator('table').count()>=6 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));shot=OUT/f'{width}_standalone.png';page.screenshot(path=str(shot));shots.append(str(shot))
 page.goto(path.as_uri());page.emulate_media(media='print');check('print all9 panels',page.locator('[role=tabpanel]:visible').count()==9);page.emulate_media(media='screen');isolate=OUT/'isolated_current.html';shutil.copyfile(solo,isolate);page.goto(isolate.as_uri());check('isolated single file renders',page.locator('h2').is_visible() and page.locator('table').count()>=6);browser.close()
check('no external resources or browser exceptions',not external and not errors);check('canonical copies identical',path.read_bytes()==(OUT/'钓鱼数值_统一币价与投放_审稿.html').read_bytes());check('all actual final file hashes match',hashlib.sha256(path.read_bytes()).hexdigest()==meta['html_sha256'] and hashlib.sha256(solo.read_bytes()).hexdigest()==meta['standalone_sha256'] and hashlib.sha256((OUT/'反推共享预算候选.json').read_bytes()).hexdigest()==meta['model_sha256'])
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'model_sha256':meta['model_sha256'],'html_sha256':meta['html_sha256'],'player_paths':count};(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
