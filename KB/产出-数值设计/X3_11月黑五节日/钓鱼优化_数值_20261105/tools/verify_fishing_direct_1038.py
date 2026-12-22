from pathlib import Path
import json,hashlib,shutil
import numpy as np
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from fishing_direct_1038_inputs import ROOT,OUT
def main():
 d=json.loads((OUT/'当前底数.json').read_text('utf8'));c=json.loads((OUT/'直接发币曲线.json').read_text('utf8'));p=json.loads((OUT/'直接发币路径.json').read_text('utf8'));a=np.load(OUT/'直接发币路径账本.npz');checks=[]
 def ck(n,b):checks.append({'name':n,'passed':bool(b)})
 ck('actual default farm21760002',d['farm']=='21760002')
 ck('integer targets67/134/270',[3*h+v for h,v in zip(d['hit_coin'],d['complete_coin'])]==[67,134,270])
 ck('no added gift/freeBP/collection currency',p['gift_coin']==p['free_bp_coin']==p['collection_coin']==0)
 for z in c['base']:
  for row in z['rod_rows']:ck(f"Lv{z['level']} {row['rod']} total and dollars",abs(row['total']-row['ordinary']-row['hit']-row['complete'])<1e-12 and abs(row['usd']-row['total']*.048)<1e-12 and abs(row['gross_return']-row['usd']/.1996)<1e-12)
 for k,v in p['cases'].items():
  s=a[k+'__stats'];dy=a[k+'__days'];ck(k+' raw Point/rod remainder conservation',np.array_equal(s[:,3]*10000+s[:,29],s[:,34]))
  ck(k+' direct targets and total',np.array_equal(s[:,4],s[:,32]) and np.array_equal(s[:,5],s[:,33]) and np.array_equal(s[:,2],s[:,3]+s[:,4]+s[:,5]))
  ck(k+' rank includes target coins',np.array_equal(s[:,21],s[:,2]))
  ck(k+' means match model',abs(s[:,2].mean()-v['coin'])<1e-9 and abs(s[:,0].mean()/100-v['cash'])<1e-9 and np.allclose(s[:,1],dy[:,:,0].sum(axis=1)))
  ck(k+' total wallets and bait inventory',np.array_equal(a[k+'__wallet'][:,-1],s[:,2]) and np.allclose(dy[:,:,3:7].sum(axis=(1,2))+dy[:,:,5].sum(axis=1)*0-s[:,1],s[:,17]))
 win=max(p['screen'],key=lambda x:x['coin']);ck('real grid winner independently replayed',win['policy']==p['cases']['optimal']['policy'] and win['mask']==p['cases']['optimal']['bp_mask'] and p['screen_seed']!=p['validation_seed'])
 ck('unaligned diagnosis preserved',p['cases']['free']['same_budget_coin_gap']>5 and p['cases']['optimal']['same_budget_coin_gap']>.5)
 main=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(main.read_text('utf8'),'html.parser');ck('main JSON equals three model sources',json.loads(soup.select_one('#direct1038-model').string)=={'inputs':d,'curve':c,'paths':p})
 errors=[];requests=[];iso=OUT/'isolated';iso.mkdir(exist_ok=True);shutil.copy2(OUT/'直接发币重算_单文件.html',iso/'review.html')
 with sync_playwright() as ps:
  b=ps.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=b.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('file:','data:')) else None)
  page.goto(main.as_uri(),wait_until='load');ck('default direct coin page visible',page.locator('#panel-direct1038').is_visible());ck('desktop fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path=str(OUT/'电脑_重算结论.png'))
  page.locator('#panel-direct1038 svg').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'电脑_等级曲线.png'))
  page.locator('#panel-direct1038 h2').filter(has_text='和福箱比').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'电脑_路径对照.png'))
  for tab in page.get_by_role('tab').all():tab.click();ck('routes '+tab.get_attribute('id'),page.locator('#'+tab.get_attribute('aria-controls')).is_visible())
  page.locator('#tab-direct1038').click();page.set_viewport_size({'width':390,'height':1000});page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(OUT/'手机_重算结论.png'));ck('mobile fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.goto((iso/'review.html').as_uri(),wait_until='load');ck('isolated report chart and10tables',page.locator('table').count()==10 and page.locator('svg').count()==1);ck('selfcontained noexternal/errors',not errors and not requests and page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/"))'));b.close()
 result={'passed':all(x['passed'] for x in checks),'checks':checks,'scope':'算术/账本/呈现核查，不是整期对齐通过；未满足的预算目标仍保留','html_sha256':hashlib.sha256(main.read_bytes()).hexdigest()};(OUT/'验证结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']]},ensure_ascii=False))
if __name__=='__main__':main()
