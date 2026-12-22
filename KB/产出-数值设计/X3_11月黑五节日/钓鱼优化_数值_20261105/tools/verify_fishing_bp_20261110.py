"""Proposal checks: reward conservation, XP and claim state, browser final paths."""
from pathlib import Path
import json,hashlib
import numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/BP_大富翁对齐_2038'
d=json.loads((OUT/'BP模型.json').read_text(encoding='utf-8'));z=np.load(OUT/'BP逐日重放.npz');checks=[];shots=[]
def ck(n,v):checks.append(dict(name=n,passed=bool(v)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ck('proposal unchanged coin anchor',d['coin_usd']==.048 and not d['configuration_written'])
ck('20 source thresholds valid',[x['cumulative_xp'] for x in d['levels']]==[2000*i for i in range(16)]+[31500,33000,34500,36000] and [x['fish_required'] for x in d['levels']]==[int(np.ceil(x['cumulative_xp']/200)) for x in d['levels']])
ck('prices and independent pack pairs',all(x['Pack'].count('|')==1 for x in d['source']['bp']) and {x['Dollar'] for x in d['source']['prices']}=={'999','1999'})
for k,r in d['rails'].items():
 total=0;prev=0
 for i,(source,dest) in enumerate(zip(r['source_by_level'],r['fishing_by_level'])):
  total+=source.get('1057',0);new=round(total/d['bait_ev_usd']['跳过动画竿'])
  ck(k+str(i)+' exact swap and rounding',{x:n for x,n in source.items() if x!='1057'}=={x:n for x,n in dest.items() if x!='9201070'} and dest.get('9201070',0)==new-prev);prev=new
ck('full tiers and free doubled once',[x['bait_total'] for x in d['rails'].values()]==[51,89,326] and 2*51+89+326==517 and d['schemes'][3]['bait_increment']==466)
ck('V not falsely valued and external excluded',d['valuation']['1057']['gems'] is None and d['rails']['SuperReward']['unknown_items']==['15490'])
for s in d['schemes'][1:]:
 p=s['price'];ck(str(s['mask'])+' incremental ROI',np.isclose(s['source_roi_at_V1_lower_bound'],(s['source_compass_increment']+s['source_known_other_increment'])/p) and all(np.isclose(v,(s['source_known_other_increment']+s['bait_increment']*d['bait_ev_usd'][rod])/p) for rod,v in s['fishing_roi_by_rod_lower_bound'].items()))
bp_gates=np.array([x['cumulative_xp'] for x in d['levels']]);base=json.loads((ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json').read_text(encoding='utf-8'))
for key,c in d['cases'].items():
 s=z[key+'_stats'];days=z[key+'_days'];levels=z[key+'_bp_levels'];p=z[key+'_purchases'];caught=days[:,:,0].cumsum(axis=1)
 expected=(caught[:,:,None]*200>=bp_gates).sum(axis=2)
 ck(key+' XP from actual bait only',np.array_equal(levels[:,:,0],expected) and np.all(levels[:,:,1]==(expected if c['mask'] else 0)))
 ck(key+' fish and stock conserved',np.array_equal(days[:,:,0].sum(axis=1),s[:,1]) and np.allclose(days[:,:,3:7].sum(axis=2).cumsum(axis=1)-caught,days[:,:,11]))
 ck(key+' paid cash exactly once',np.allclose(p[:,-1,:]@np.array([s['cents'] if i!=4 else round(d['schemes'][c['mask']]['price']*100) for i,s in enumerate(base['catalog'])]),s[:,0]) and np.all(s[:,0]<=round(c['cap']*100)))
 ck(key+' stats align',np.isclose(s[:,2].mean(),c['coin']) and np.isclose(levels[:,-1,0].mean(),c['level']) and np.isclose((levels[:,-1,0]==20).mean(),c['full_rate']))
 free=np.array(d['rails']['FreeReward']['bait_by_level'])*(2 if c['mask']&2 else 1)
 paid=(np.array(d['rails']['AdvanceReward']['bait_by_level']) if c['mask']&1 else np.zeros(20))+(np.array(d['rails']['SuperReward']['bait_by_level']) if c['mask']&2 else np.zeros(20))
 source_free=np.take(np.r_[0,free.cumsum()],levels[:,:,0]);source_paid=np.take(np.r_[0,paid.cumsum()],levels[:,:,1])
 ck(key+' reward timing and no false full payout',np.allclose(source_free,days[:,:,4].cumsum(axis=1)) and np.all(source_paid[:,-1]<=paid.sum()) and np.isclose(source_paid[:,-1].mean(),c['bp_paid_bait']))
ck('28 ID checks and native row IDs',len(d['id_audit'])==28 and not any(x['collision'] for x in d['id_audit']) and d['level_row_ids']==list(range(923001,923021)) and all(v<10000 for x in d['candidate_ids'] if x['table']=='ActvScore__ActvScoreTask' for v in x['values']))
ck('frozen input models',sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json')==d['basis_model_sha256']=='fad6649c37e96e865b77d473a6ff923926c25895e97e18863f8730cfae7f448d' and sha(ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json')==d['emission_model_sha256']=='df6b881cfb411aa6e330f826e1516c1536b9e2f2db17d0aed6796a0ce0a0efe6')
main=ROOT/'正式值_给98_20261109.html';solo=OUT/'钓鱼BP_单文件.html';errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100});page.goto(main.as_uri()+'#bp');page.reload();ck(str(width)+' main embedded',json.loads(page.locator('#fishing-emission-budget-combined').text_content())['bp_proposal']==d)
  for tab in page.locator('[role=tab]').all():
   tab.click();ck(str(width)+' '+tab.get_attribute('id'),page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('#tab-bp').click();page.evaluate('scrollTo(0,0)');shot=OUT/f'{width}_BP主文档.png';page.screenshot(path=str(shot));shots.append(str(shot))
  page.goto(solo.as_uri());ck(str(width)+' standalone embedded and fits',json.loads(page.locator('#fishing-bp-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  h=page.locator('h3').filter(has_text='4. 逐级');h.evaluate('(e)=>scrollTo(0,e.offsetTop-20)');ck(str(width)+' exactly20levels',h.locator('xpath=following-sibling::div[1]').locator('tr').count()==21);shot=OUT/f'{width}_BP逐级表.png';page.screenshot(path=str(shot));shots.append(str(shot))
 page.goto(main.as_uri());page.emulate_media(media='print');ck('eleven print panels',page.locator('[role=tabpanel]:visible').count()==11);browser.close()
ck('no external resources or JS failures',not errors and not external)
meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));ck('final actual bytes',sha(main)==meta['html_sha256'] and sha(solo)==meta['standalone_sha256']);ck('canonical MD contains proposal',(OUT/'BP方案.md').read_text(encoding='utf-8') in (ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8'))
result=dict(passed=all(x['passed'] for x in checks),checks=checks,screenshots=shots,html_sha256=sha(main),standalone_sha256=sha(solo),model_sha256=sha(OUT/'BP模型.json'));(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(passed=result['passed'],checks=len(checks),failed=[x for x in checks if not x['passed']],screenshots=shots),ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
