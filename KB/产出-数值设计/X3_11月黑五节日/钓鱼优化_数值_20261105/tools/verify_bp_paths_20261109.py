"""18:15 scoped numerical ledger and final-path headless acceptance."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from playwright.sync_api import sync_playwright
from fishing_experience_20261109 import inputs
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/BP纳入路径_1815'
d=json.loads((OUT/'BP路径模型.json').read_text(encoding='utf-8'));old=json.loads(Path(d['frozen_model']).read_text(encoding='utf-8'));a=np.load(OUT/'BP逐批总账.npz');meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
def eq(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8)
check('shop and reward proposal exactly frozen',all(d[k]==old[k] for k in ['proposal','shop_base','shop_specific','coin_usd','finite_depth']))
check('screen and independent validation player streams do not overlap',not ({d['screen_seed']+i*1009 for i in range(128)}&{d['validation_seed']+i*1009 for i in range(d['players_per_case'])}))
check('P2 source hashes current',all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in d['source_sha256'].items()))
p=d['proposal'];pc=np.array([x['new_coin'] for x in p['pack_coin']]);prices=np.array([x['cents'] for x in p['pack_coin']]);fc=np.array(p['free_bp_by_level']);gg=np.array(p['collection_gates']);gc=np.array(p['collection_coin']);_,_,_,_,args=inputs()
check('BP actual original schedule totals',args[12].sum()==50 and args[13].sum()==275 and args[14].sum()==5 and prices[4]==999 and pc[4]==240)
keys=[k[:-len('__stats')] for k in a.files if k.endswith('__stats')]
for key in keys:
 s=a[key+'__stats'];buys=a[key+'__purchases'];bpl=a[key+'__bp_levels'];u=a[key+'__unique'];w=a[key+'__wallet'];ev=a[key+'__events'];ms=a[key+'__milestones']
 calc=s[:,2]+buys[:,-1,:]@pc+np.array([fc[:i].sum() for i in bpl[:,-1,0]])+(u[:,-1,None]>=gg)@gc
 check(key+' source conservation and one BP240',np.array_equal(calc,w[:,-1]) and np.array_equal(s[:,0],buys[:,-1,:]@prices))
 check(key+' BP level monotone and paid only if bought',np.all((bpl>=0)&(bpl<=20)) and np.all(np.diff(bpl,axis=1)>=0) and np.all((bpl[:,:,1]==0)|(buys[:,:,4]>0)))
 check(key+' never both fullbuy and individual rods',not np.any((buys[:,-1,3]>0)&(buys[:,-1,:3].sum(axis=1)>0)))
 check(key+' prefix source equality',np.allclose(ev[:,11],ev[:,4]+ev[:,8]+ev[:,9]+ev[:,10]) and np.allclose(ev[:,3],ev[:,16:]@prices) and np.allclose(ev[:,9],ev[:,16:]@pc))
 if key in d['cases']:
  z=d['cases'][key]
  check(key+' budget and quota',np.all(s[:,0]<=z['cap']) and np.all(buys[:,-1,:]<=np.array(z['quota'])))
  check(key+' BP inclusion decision and no advance 275',np.all(buys[:,-1,4]==(1 if z['bp_mode']==1 else 0)) and np.max(bpl[:,0,1])<20)
  check(key+' report means',eq(w[:,-1].mean(),z['coin']) and eq(s[:,0].mean()/100,z['cash']) and np.allclose(w.mean(axis=0),z['daily_coin']))
  check(key+' first level not all BP levels',ev[0,12]<20)
 else:
  goal=int(key.split('_')[1]);kind=key.split('_')[-1];g=d['goals'].index(goal)
  row=next(x for x in d['goal_rows'] if x['goal']==goal)[kind];hit=ms[:,g,0]>=0
  calc_cost=np.where(hit,ms[:,g,0],s[:,0]).mean()/100
  check(key+' first-hit cost includes failure and exact prefix',eq(calc_cost,row['expected_cash']) and eq(hit.mean(),row['hit_rate']) and eq(np.array(row['sample_prefix_counts'])@prices/100,row['sample_cash']))
  first=next(e for e in ev if e[11]>=goal)
  check(key+' goal recorded at actual credit event',np.array_equal(first[16:],row['sample_prefix_counts']) and eq(first[3]/100,row['sample_cash']) and eq(first[3],ms[0,g,0]))
check('both BP modes compared, previous known portfolio retained',d['search']['period_candidates']>204 and d['winner']=='best_bp' and d['cases']['best_no_bp']['coin']>=old['cases']['optimal']['coin'])
text=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('truthful changed alignment boundary',all(s in text for s in ['原“代表路径约±3%对齐”不能继续套用','没有改TSV或98代码','不是任意礼包组合的全局最低价','三目标比例本轮暂不改','52%～67%','×50']))
source=ROOT/'正式值_给98_20261109.html'
check('final hash current',hashlib.sha256(source.read_bytes()).hexdigest()==meta['html_sha256'])
errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:external.append(q.url) if not q.url.startswith(('file:','data:')) else None)
 page.goto(source.as_uri(),wait_until='load')
 check('embedded actual model',json.loads(page.locator('#bp-path-model').text_content())==d)
 check('eight sections default value first',page.locator('[role=tab]').count()==8 and page.locator('#panel-value').is_visible())
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
  for key in meta['panels']:
   page.locator('#tab-'+key).click();page.locator('#panel-'+key).evaluate('(e)=>scrollTo(0,e.offsetTop-70)')
   check(f'{width} {key} body fits and single selected',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('[role=tabpanel]:visible').count()==1)
   if key in ['value','bp','paths','experience','exchange']:
    out=OUT/f'{width}_{key}.png';page.screenshot(path=str(out));shots.append(str(out))
  page.locator('#tab-value').focus();page.keyboard.press('End');check(str(width)+' keyboard End',page.locator('#panel-scope').is_visible());page.keyboard.press('Home');page.keyboard.press('ArrowRight');check(str(width)+' keyboard arrow',page.locator('#panel-bp').is_visible())
 page.goto(source.as_uri()+'#exchange',wait_until='load');check('exchange deep link',page.locator('#panel-exchange').is_visible())
 page.emulate_media(media='print');check('print all panels',page.locator('[role=tabpanel]:visible').count()==8)
 check('no markdown headings leak into prose',page.locator('p').evaluate_all('(xs)=>xs.every(x=>!/^### /m.test(x.textContent))'))
 check('no empty table cells/external dependency/runtime error',page.locator('td,th').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim())') and not errors and not external)
 browser.close()
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256']}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
