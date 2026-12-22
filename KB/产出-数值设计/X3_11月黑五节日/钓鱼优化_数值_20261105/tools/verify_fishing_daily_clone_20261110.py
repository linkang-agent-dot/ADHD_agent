"""Final-report acceptance, confined to the daily precedent proposal."""
from pathlib import Path
import json,hashlib,subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/每日礼包_案例换皮_2001';d=json.loads((OUT/'换皮源与ID查重.json').read_text(encoding='utf-8'));meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(n,ok):checks.append({'name':n,'passed':bool(ok)})
for n,h in d['source_sha256'].items():
 raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',d['source_commit']+':gdconfig/tsv/'+n+'.tsv']);check('source '+n,hashlib.sha256(raw).hexdigest()==h)
check('source Type39 one threshold',d['source']['ActvOnline__ActvOnline'][0]['ActvType']=='39' and d['source']['ActvKVKTask__ActvKvkTask'][0]['Parameter1']=='105')
check('no Pack or configuration mutations',not d['pack_changes'] and not d['configuration_written'])
check('equivalent entry budget and extra35',d['entry_gross_unit_usd']['shovel']==d['entry_gross_unit_usd']['bait'] and d['source_shovel']==d['proposed_bait']==5 and d['maximum_7day_direct_bait']==35)
check('all candidate keys audited cross four branches',len(d['id_audit'])==28 and not any(x['exists'] for x in d['id_audit']) and not any(x['reserved'] for x in d['candidate_ids']))
check('fish EV not substituted by entry cost',abs(d['bait_ev_award_usd'][0]-1.2834568)<1e-5 and abs(d['bait_ev_award_usd'][1]-1.9619472)<1e-5)
errors=[];requests=[];p=ROOT/'正式值_给98_20261109.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.goto(p.as_uri());combined=json.loads(page.locator('#fishing-daily-clone-combined').text_content());check(str(width)+' embedded current model',combined['daily_clone']==d)
  basis=json.loads((ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json').read_text(encoding='utf-8'));check(str(width)+' baseline unchanged',combined['basis']==basis)
  for key in ['basis','diff','target','puzzle','daily','paths','experience','exchange','emission']:
   page.locator('#tab-'+key).click();check(str(width)+' '+key+' panel fits',page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.goto(p.as_uri()+'#daily');page.locator('#panel-daily').evaluate('(e)=>scrollTo(0,e.offsetTop-75)');out=OUT/f'{width}_current_daily.png';page.screenshot(path=str(out));shots.append(str(out));check(str(width)+' deep link',page.locator('#panel-daily').is_visible())
  page.locator('#tab-daily').focus();page.keyboard.press('ArrowRight');check(str(width)+' keyboard',page.locator('#panel-paths').is_visible());page.goto((OUT/'每日礼包_案例换皮_单文件.html').as_uri());check(str(width)+' standalone model and fits',json.loads(page.locator('#fishing-daily-clone-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));out=OUT/f'{width}_standalone.png';page.screenshot(path=str(out));shots.append(str(out))
 page.goto((OUT/'每日礼包_案例换皮_单文件.html').as_uri());check('standalone visible title and full tables',page.locator('h2').is_visible() and page.locator('table').count()==5 and '每日首次单笔' in page.locator('article').inner_text())
 page.goto(p.as_uri());page.emulate_media(media='print');check('print nine panels',page.locator('[role=tabpanel]:visible').count()==9);browser.close()
check('self-contained and no JS errors',not requests and not errors)
check('canonical copy and checksum',p.read_bytes()==(OUT/'钓鱼数值_含案例换皮_审稿.html').read_bytes() and hashlib.sha256(p.read_bytes()).hexdigest()==meta['html_sha256'])
md=(OUT/'换皮方案.md').read_text(encoding='utf-8');check('MD and model bound',md in (ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8') and hashlib.sha256((OUT/'换皮源与ID查重.json').read_bytes()).hexdigest()==meta['model_sha256'])
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256']};(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
