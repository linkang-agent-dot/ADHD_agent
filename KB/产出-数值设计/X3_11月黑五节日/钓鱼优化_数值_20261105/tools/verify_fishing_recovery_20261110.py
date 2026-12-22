"""R2100 final file arithmetic, audit and browser verification, no gameplay rerun."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from playwright.sync_api import sync_playwright
from token_value_basis import bait_recovery_usd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/鱼饵回收1钻_2038';d=json.loads((OUT/'回收模型.json').read_text(encoding='utf-8'));checks=[];shots=[]
def ck(n,v):checks.append(dict(name=n,passed=bool(v)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ck('terminal exactly1 diamond .002 USD',d['bait_terminal_gems']==1 and d['bait_terminal_usd']==bait_recovery_usd()==.002)
ck('fish and coin unchanged',d['fish_recovery_reward']==0 and d['coin_recovery_item']=='1008' and d['coin_recovery_count']==1 and d['coin_usd']==.048)
ck('R2100 actual source',len(d['reward2100'])==1 and d['reward2100'][0]['ItemID']=='1002' and d['reward2100'][0]['MinNum']=='1')
seen=0
for src in d['stock_sources']:
 p=Path(src['path']);ck(p.name+' unchanged',sha(p)==src['sha256']);z=np.load(p)
 for key in z.files:
  if not key.endswith('stats'):continue
  stock=z[key][:,17];row=d['cases'][seen];seen+=1
  ck(str(seen)+' stock expectation x1',row['players']==len(stock) and row['stock_mean']==float(stock.mean()) and row['stock_p95']==float(np.percentile(stock,95)) and row['stock_max']==int(stock.max()) and row['retake_gems']==float(stock.mean()) and row['retake_usd']==float(stock.mean()/500))
ck('all46 cases only end stock',seen==len(d['cases'])==46)
ck('pressure cases explicit not population forecasts',[(s['stock'],s['new_gems'],s['new_usd'],s['obsolete_200_gems']) for s in d['stress']]==[(2,2,.004,400),(502,502,1.004,100400),(5002,5002,10.004,1000400)])
basis=json.loads((ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json').read_text(encoding='utf-8'));c=basis['catalog'];bound=sum(x['bait']*x['limit'] for x in c[14:])+sum(x['bait'] for x in c[6:14])+50+85+325+14+196
ck('single farm loose supply bound',bound==d['scope_supply_upper_bound']==47765 and d['scope_supply_upper_bound_usd']==95.53)
ck('legacy helper and draft terminal units fixed',"'unused_bait_diamonds':1" in (ROOT/'tools/target_v2.py').read_text(encoding='utf-8') and 'bait=1/500;' in (ROOT/'tools/target_v2.py').read_text(encoding='utf-8'))
active=json.loads((ROOT/'收口_20261109/ACTIVE_NUMERIC_POLICY.json').read_text(encoding='utf-8'));ck('active confirmed1',active['unused_bait_recovery_gems']==1 and active['coin_usd']==.048 and not active['configuration_written'])
hist=json.loads((OUT/'历史纠错扫描.json').read_text(encoding='utf-8'));ck('all marked historical docs have withdrawal',all('recovery-withdrawn-2038' in (ROOT/f).read_text(encoding='utf-8') if f.endswith('.html') else '回收口径更正（20:38）' in (ROOT/f).read_text(encoding='utf-8') for f in hist['marked_historical_documents']))
main=ROOT/'正式值_给98_20261109.html';solo=OUT/'鱼饵回收1钻_单文件.html';errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100});page.goto(main.as_uri()+'#retake');page.reload();ck(str(width)+' main embedded',json.loads(page.locator('#fishing-emission-budget-combined').text_content())['recovery_policy']==d)
  for tab in page.locator('[role=tab]').all():
   tab.click();ck(str(width)+' '+tab.get_attribute('id'),page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('#tab-basis').click();ck(str(width)+' front anchor visible',page.locator('#recovery-anchor-note').is_visible() and '$0.002' in page.locator('#recovery-anchor-note').inner_text());page.locator('#tab-retake').click();page.evaluate('scrollTo(0,0)');shot=OUT/f'{width}_R2100主文档.png';page.screenshot(path=str(shot));shots.append(str(shot))
  page.goto(solo.as_uri());ck(str(width)+' standalone fits and matches',json.loads(page.locator('#fishing-recovery-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('h3').filter(has_text='2. 超R').evaluate('(e)=>scrollTo(0,e.offsetTop-20)');shot=OUT/f'{width}_R2100压力情景.png';page.screenshot(path=str(shot));shots.append(str(shot))
 page.goto(main.as_uri());page.emulate_media(media='print');ck('twelve print sections',page.locator('[role=tabpanel]:visible').count()==12);browser.close()
ck('no external or JS error',not external and not errors);meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));ck('final actual byte hashes',sha(main)==meta['html_sha256'] and sha(solo)==meta['standalone_sha256']);ck('canonical MD recovery',(OUT/'回收方案.md').read_text(encoding='utf-8') in (ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8'))
result=dict(passed=all(x['passed'] for x in checks),checks=checks,screenshots=shots,html_sha256=sha(main),standalone_sha256=sha(solo),model_sha256=sha(OUT/'回收模型.json'));(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':shots},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
