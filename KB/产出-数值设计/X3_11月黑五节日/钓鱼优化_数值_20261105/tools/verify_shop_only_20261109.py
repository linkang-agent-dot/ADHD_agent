from pathlib import Path
import csv,json,hashlib
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/商店照抄_1818';source=ROOT/'正式值_给98_20261109.html'
d=json.loads((OUT/'商店表.json').read_text(encoding='utf-8'));a=list(csv.reader(Path(d['source_tsv']).open(encoding='utf-8-sig'),delimiter='\t'));rows=[dict(zip(a[5],x)) for x in a[6:] if x and x[0].isdigit()];ref=[x for x in rows if x['ContentID']=='1357'];checks=[];shots=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
check('base15 exact frozen source',len(ref)==15 and all((z['item'],z['quantity'],z['price'],z['limit'])==(x['ChangeItem'],int(x['ChangeItemNum']),int(x['NeedItemNum']),int(x['Limit'])) for z,x in zip(d['base16'][:15],ref)))
check('slot minute copied',d['base16'][15]['item']=='11001' and d['base16'][15]['price']==d['base16'][15]['quantity']==1 and d['base16'][15]['limit']==0)
check('pause flag and downstream invalid',json.loads((ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json').read_text(encoding='utf-8'))['downstream_paused'] and not d['downstream_results_valid'])
check('main and standalone exact',source.read_bytes()==(OUT/'商店照抄_审稿.html').read_bytes())
errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:external.append(q.url) if not q.url.startswith(('file:','data:')) else None)
 page.goto(source.as_uri(),wait_until='load')
 check('shop-only model and 16+3 rows',json.loads(page.locator('#shop-only-model').text_content())==d and page.locator('table').count()==2 and page.locator('table').nth(0).locator('tbody tr').count()==16 and page.locator('table').nth(1).locator('tbody tr').count()==3)
 check('pause notice visible and no old dollar path table','18:15及更早下游结果暂不作为有效结论' in page.locator('main').inner_text() and '9721' not in page.locator('main').inner_text())
 for w in [1440,390]:
  page.set_viewport_size({'width':w,'height':1100 if w==1440 else 1000});page.evaluate('scrollTo(0,0)');check(str(w)+' body fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));p=OUT/f'{w}_shop.png';page.screenshot(path=str(p));shots.append(str(p))
 check('no browser errors/external deps',not errors and not external);browser.close()
out={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':hashlib.sha256(source.read_bytes()).hexdigest()};(OUT/'核对结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False));raise SystemExit(0 if out['passed'] else 1)
