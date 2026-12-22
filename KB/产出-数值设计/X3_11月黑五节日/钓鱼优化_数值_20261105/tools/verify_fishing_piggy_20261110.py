"""Fresh arithmetic, reset-state, untouched-basis and final-path browser checks."""
from pathlib import Path
import json,hashlib
import numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/存钱罐_大富翁对齐_2037'
d=json.loads((OUT/'存钱罐模型.json').read_text(encoding='utf-8'));z=np.load(OUT/'存罐逐日重放.npz');checks=[];shots=[]
def ck(name,value):checks.append(dict(name=name,passed=bool(value)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ck('unique .048 and proposal only',d['coin_usd']==.048 and not d['configuration_written'])
ck('four snapshots ID no collision',len(d['id_audit'])==16 and not any(x['collision'] for x in d['id_audit']))
ck('source tiers exact',[(x['PiggyBankNeedCount'],x['PiggyBankNeedCount2'],x['PiggyBankNeedCount3'],x['PiggyBankTriggerStep']) for x in d['source']['voyage']]==[('10','20','30','6')]*4)
for i,t in enumerate(d['tiers']):
 fixed=t['gem']*.002+t['vip100_item']*.4
 ck(f'tier{i} source formula',np.isclose(t['source_roi'],(t['source_compass']+fixed)/t['price']))
 ck(f'tier{i} candidate ROI relative within .2%',abs(t['roi_by_rod']['跳过动画竿']/t['source_roi']-1)<.002)
 ck(f'tier{i} full rod EV formula',all(np.isclose(t['roi_by_rod'][rod],(fixed+t['bait']*ev)/t['price']) for rod,ev in d['basis_bait_ev_usd'].items()))
for key,c in d['cohorts'].items():
 s=z[key+'_stats'];days=z[key+'_days'];p=z[key+'_purchases'];last=p[:,-1,[5,22,23]]
 ck(key+' sample stats',len(s)==1024 and np.isclose(s[:,1].mean(),c['fish']) and np.isclose(s[:,0].mean()/100,c['cash']))
 ck(key+' progress actual caught/reset',np.array_equal(days[:,0,14],days[:,0,0]) and np.array_equal(days[:,1:,14],days[:,1:,0]+np.where(days[:,:-1,15]>0,0,days[:,:-1,14])))
 diff=np.diff(p[:,:, [5,22,23]],axis=1,prepend=np.zeros((1024,1,3)))
 ck(key+' per day limits and purchase thresholds',np.all((diff>=0)&(diff<=1)) and all(np.all(days[:,:,14][diff[:,:,j]>0]>=gate) for j,gate in enumerate([60,120,180])))
 ck(key+' purchase numbers/cash',np.allclose(last.mean(axis=0),c['purchases']) and np.isclose((last@np.array([1999,4999,9999])).mean()/100,c['piggy_cash']))
 ck(key+' cash budget and daily cap',np.all(s[:,0]<=round(c['cap']*100)) and np.all(days[:,:,2].cumsum(axis=1)<=np.array([round(c['cap']*100)*(i+1)//7 for i in range(7)])))
ck('frozen base unchanged',sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json')==d['basis_model_sha256']=='fad6649c37e96e865b77d473a6ff923926c25895e97e18863f8730cfae7f448d')
ck('frozen currency unchanged',sha(ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json')==d['emission_model_sha256']=='df6b881cfb411aa6e330f826e1516c1536b9e2f2db17d0aed6796a0ce0a0efe6')
main=ROOT/'正式值_给98_20261109.html';solo=OUT/'钓鱼存钱罐_单文件.html';errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1050});page.goto(main.as_uri()+'#piggy');page.reload()
  ck(str(width)+' actual embedded model',json.loads(page.locator('#fishing-emission-budget-combined').text_content())['piggy_proposal']==d)
  for tab in page.locator('[role=tab]').all():
   tab.click();ck(str(width)+' '+tab.get_attribute('id')+' visible and fits',page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('#tab-piggy').click();page.evaluate('scrollTo(0,0)');shot=OUT/f'{width}_存罐主文档.png';page.screenshot(path=str(shot));shots.append(str(shot))
  page.goto(solo.as_uri());ck(str(width)+' standalone fits embedded',json.loads(page.locator('#fishing-piggy-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('h3').filter(has_text='2. 逐档内容').evaluate('(e)=>scrollTo(0,e.offsetTop-20)');shot=OUT/f'{width}_存罐逐档ROI.png';page.screenshot(path=str(shot));shots.append(str(shot))
 page.goto(main.as_uri());page.emulate_media(media='print');ck('ten print sections',page.locator('[role=tabpanel]:visible').count()==10);browser.close()
ck('no requests or JS errors',not errors and not external)
meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));ck('final byte hashes',sha(main)==meta['html_sha256'] and sha(solo)==meta['standalone_sha256'])
ck('MD contains proposal',(OUT/'存钱罐方案.md').read_text(encoding='utf-8') in (ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8'))
result=dict(passed=all(x['passed'] for x in checks),checks=checks,screenshots=shots,html_sha256=sha(main),standalone_sha256=sha(solo),model_sha256=sha(OUT/'存钱罐模型.json'))
(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(passed=result['passed'],checks=len(checks),failed=[x for x in checks if not x['passed']],screenshots=shots),ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
