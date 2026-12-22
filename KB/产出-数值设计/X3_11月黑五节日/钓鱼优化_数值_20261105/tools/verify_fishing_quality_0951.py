"""Fresh offline arithmetic, ledger, grouping witness and final-path browser validation."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261110/品质三目标与逐条_0951'
def main():
 c=json.loads((OUT/'品质曲线精算.json').read_text('utf8'));d=json.loads((OUT/'品质逐条代表路径.json').read_text('utf8'));m=json.loads((OUT/'e8配置映射.json').read_text('utf8'));a=np.load(OUT/'品质逐条路径账本.npz');checks=[]
 def check(n,b):checks.append({'name':n,'passed':bool(b)})
 check('same coin marker .048',c['coin_usd']==d['coin_usd']==.048)
 check('quality-only budgets and 50/50 within2%',all(abs(sum(h)/(sum(h)+v)-.5)<=.02 for h,v in zip(c['hit_points_by_round_quality_and_hit_order'],c['completion_points_by_round_quality'])))
 check('quality exact adjacent drop <=5%',c['worst_adjacent_change']>=-.05)
 check('unique proposed IDs checked all4branches',len(m['id_audit'])==12 and not any(x['collision'] for x in m['id_audit']))
 best=max(d['screen'],key=lambda x:x['coin']);check('final rounded grants choose actual grid winner',best['policy']==d['cases']['optimal']['policy'] and best['bp_mask']==d['cases']['optimal']['bp_mask'])
 check('no cumulative cash/level reward lookup',d['no_cumulative_cash_mechanism'] and d['no_level_reward_lookup'])
 for k,v in d['cases'].items():
  s=a[k+'__stats'];f=a[k+'__features'];gift=f@np.array([x['coin'] for x in d['grant_units']]);coin=a[k+'__final_coin']
  check(k+' ordinary numerator conservation',np.allclose(s[:,3]*1e8+s[:,29],(s[:,21]*10000+s[:,31])*c['ordinary_coin_bps']))
  check(k+' target numerator conservation',np.array_equal((s[:,4]+s[:,5])*10000+s[:,30],(s[:,32]+s[:,33])*c['target_coin_bps']))
  check(k+' integer inventory and payout conservation',np.all(coin==np.floor(coin)) and abs(coin.mean()-v['coin'])<1e-9 and np.allclose(coin,s[:,2]+gift+v['free_bp_coin']))
  check(k+' rounds split',np.array_equal(s[:,23:26].sum(axis=1),s[:,6]))
  check(k+' cash/ordinary/round stats',abs(v['cash']-s[:,0].mean()/100)<1e-9 and abs(v['rounds']-s[:,6].mean())<1e-9)
 check('representative paths within5%, accepted diagnostics excluded',all(abs(v['relative_error'])<.05 for k,v in d['cases'].items() if not k.startswith('accepted_')))
 # A deterministic state-transition witness: ABCABC can complete two rounds inside a request.
 # This is an executable specification, not proof that game code has been implemented.
 def witness(group):
  seen=set();rounds=0;ordinary=0;ot=0;target=0;tt=0;first=set();rebate=0
  tape=[(0,2),(1,4),(2,10),(0,2),(1,4),(2,10)]*5
  for start in range(0,len(tape),group):
   for fish,p in tape[start:start+group]:
    ot+=p*12000*5000;v,ot=divmod(ot,100000000);ordinary+=v
    if fish not in first:first.add(fish);rebate+=3
    if fish not in seen:
     tt+=[11,11,12][len(seen)]*100;v,tt=divmod(tt,10000);target+=v;seen.add(fish)
     if len(seen)==3:
      tt+=3400;v,tt=divmod(tt,10000);target+=v;rounds+=1;seen.clear()
  return ordinary,ot,target,tt,rounds,rebate
 check('same fish tape grouping1/5/10 equal including fractional carry',witness(1)==witness(5)==witness(10))
 check('ABCABC tails count next round',witness(10)[4]==10)
 source=ROOT/'正式值_给98_20261109.html';errors=[];external=[]
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page(viewport={'width':1440,'height':1100})
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
  page.goto(source.as_uri(),wait_until='load');check('final page defaults new 0951 tab',page.locator('#panel-quality0951').is_visible())
  check('desktop page fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path=str(OUT/'电脑_当前品质方案.png'))
  page.locator('#panel-quality0951 h2').filter(has_text='代表路径 A').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'电脑_代表路径.png'))
  for tab in page.get_by_role('tab').all():
   tab.click();control=tab.get_attribute('aria-controls');check('tab '+control+' routes',page.locator('#'+control).is_visible())
  page.locator('#tab-quality0951').click();page.set_viewport_size({'width':390,'height':1000});page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(OUT/'手机_当前品质方案.png'));check('mobile page fits with scrollable tables',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.goto((OUT/'品质三目标与逐条_单文件.html').as_uri(),wait_until='load');check('standalone tables render',page.locator('table').count()>=7);check('no JS errors/external requests',not errors and not external);browser.close()
 result={'passed':all(x['passed'] for x in checks),'checks':checks,'errors':errors,'external':external,'scope':'offline calculation and proposal display only; no game implementation verified','html_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'model_sha256':hashlib.sha256((OUT/'品质逐条代表路径.json').read_bytes()).hexdigest()};(OUT/'验证结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']]},ensure_ascii=False))
if __name__=='__main__':main()
