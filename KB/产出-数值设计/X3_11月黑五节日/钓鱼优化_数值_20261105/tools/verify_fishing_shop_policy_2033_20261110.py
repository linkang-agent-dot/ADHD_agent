"""20:33 source/count/optional-choice acceptance; no replay of currency simulations."""
from pathlib import Path
import json,hashlib,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/统一币价与投放_2020';p=json.loads((OUT/'商店15主表_21参考_2033.json').read_text(encoding='utf-8'));meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
modelpath=OUT/'反推共享预算候选.json';model=json.loads(modelpath.read_text(encoding='utf-8'))
check('reference current document binding',hashlib.sha256(Path(p['reference_path']).read_bytes()).hexdigest()==p['reference_sha256'])
check('15main 21reference 6optional',len(p['main'])==p['main_count']==15 and len(p['slot_all_rows'])==p['slot_reference_count']==21 and len(p['optional'])==6)
check('all main rows original box rows',p['main']==[x for x in model['shop'] if x['source'].startswith('1357')] and [x['source'] for x in p['main']]==[str(i) for i in range(135701,135716)])
check('optional exactly 3791016 through21 none selected',[x['source_row'] for x in p['optional']]==[str(i) for i in range(3791016,3791022)] and not p['selected_optional_rows'] and all(not x['selected'] for x in p['optional']))
check('true medal IDs never entry prices',p['reference_currency_items']=={'fishing':'9201077','box':'1243','slot':'3791002'} and p['excluded_entry_items']=={'box':'1242','slot':'3791001'} and p['coin_usd']==.048 and p['coin_gems']==24)
check('optional exact item prices limits',[(x['item'],x['quantity'],x['price'],x['limit']) for x in p['optional']]==[('11001',1,1,0),('180079',1,150,99),('180080',1,150,99),('180083',1,150,5),('180084',1,300,1),('180088',1,300,3)])
check('finite inventory without optional choices',p['main_finite_coin_depth']==120848 and p['all_optional_finite_coin_depth']==31650 and p['main_finite_coin_depth']+p['all_optional_finite_coin_depth']==152498)
check('special cards10 and interaction quoted by medal',[x['price'] for x in p['special'][:3]]==[150,300,10000] and sum(x['limit'] for x in p['special'][:2])==10 and all(x['cost_usd']==x['price']*.048 for x in p['special'][:3]))
e=p['island_evidence'];check('island asset chain verified not hero stage price',e['exchange']['ChangeItem']=='81195' and e['item']['UseParameter']=='1026|1|-1' and '岛屿皮肤' in e['item']['Desc'] and p['special'][-1]['price'] is None and p['special'][-1]['cost_usd'] is None)
check('no configuration or currency model edits',not p['configuration_written'] and hashlib.sha256(modelpath.read_bytes()).hexdigest()==p['source_emission_model_sha256']=='df6b881cfb411aa6e330f826e1516c1536b9e2f2db17d0aed6796a0ce0a0efe6')
errors=[];external=[];main=ROOT/'正式值_给98_20261109.html';solo=OUT/'统一币价与投放_单文件.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.goto(main.as_uri()+'#emission');page.reload();combined=json.loads(page.locator('#fishing-emission-budget-combined').text_content());check(str(width)+' current policy embedded',combined['shop_current_policy']==p and combined['emission_candidate']==model)
  panel=page.locator('#panel-emission');head=panel.locator('h3').filter(has_text='1. 照抄后的新商店');main_table=head.locator('xpath=following-sibling::div[1]');check(str(width)+' real main table exactly15',main_table.locator('tr').count()==16 and '1分钟通用加速' not in main_table.inner_text());opt=panel.locator('h3').filter(has_text='1A. 独立可选表');opt_table=opt.locator('xpath=following-sibling::div[1]');check(str(width)+' real optional table6 unselected',opt_table.locator('tr').count()==7 and opt_table.locator('td',has_text='未选').count()==6)
  for key in meta['panels']:
   page.locator('#tab-'+key).click();check(str(width)+' '+key+' fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('[role=tabpanel]:visible').count()==1)
  page.goto(main.as_uri()+'#emission');page.reload();panel=page.locator('#panel-emission');panel.locator('h3').filter(has_text='1. 照抄后的新商店').evaluate('(e)=>scrollTo(0,e.offsetTop-90)');shot=OUT/f'{width}_2033_main15.png';page.screenshot(path=str(shot));shots.append(str(shot))
  page.goto(solo.as_uri());check(str(width)+' standalone policy and body',json.loads(page.locator('#fishing-shop-policy-current').text_content())==p and page.locator('h2').is_visible());page.locator('h3').filter(has_text='1A. 独立可选表').evaluate('(e)=>scrollTo(0,e.offsetTop-24)');check(str(width)+' standalone fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));shot=OUT/f'{width}_2033_optional6.png';page.screenshot(path=str(shot));shots.append(str(shot))
 page.goto(main.as_uri());page.emulate_media(media='print');check('all current print panels',page.locator('[role=tabpanel]:visible').count()==len(meta['panels']));page.emulate_media(media='screen');isolate=OUT/'isolated_2033.html';shutil.copyfile(solo,isolate);page.goto(isolate.as_uri());check('isolated report visible',page.locator('h2').is_visible() and page.locator('#fishing-shop-policy-current').count()==1);browser.close()
check('no external resources or browser errors',not errors and not external)
check('actual final file hashes',hashlib.sha256(main.read_bytes()).hexdigest()==meta['html_sha256'] and hashlib.sha256(solo.read_bytes()).hexdigest()==meta['standalone_sha256'])
check('canonical MD updated',(OUT/'可选货架与专属报价_2033.md').read_text(encoding='utf-8') in (ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8'))
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256'],'shop_policy_sha256':hashlib.sha256((OUT/'商店15主表_21参考_2033.json').read_bytes()).hexdigest(),'emission_model_unchanged':True};(OUT/'商店口径2033_核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
