"""18:15 scoped numerical ledger and final-path headless acceptance."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from playwright.sync_api import sync_playwright
from fishing_basis_inputs_20261109 import inputs
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/基础表统一重算_1846'
d=json.loads((OUT/'基础表统一模型.json').read_text(encoding='utf-8'));old=json.loads(Path(d['frozen_model']).read_text(encoding='utf-8'));a=np.load(OUT/'基础表逐批总账.npz');meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));checks=[];shots=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
def eq(a,b):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8)
check('shop frozen and authoritative basis anchor',all(d[k]==old[k] for k in ['shop_base','shop_specific','coin_usd','finite_depth']) and d['proposal']['point_to_coin_bps']==10000 and not d['proposal']['target_rewards_multiplied'])
check('screen and independent validation player streams do not overlap',not ({d['screen_seed']+i*1009 for i in range(128)}&{d['validation_seed']+i*1009 for i in range(d['players_per_case'])}))
check('P2 source hashes current',all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in d['source_sha256'].items()))
check('basis implementation hashes current',all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in d['implementation_sha256'].items()))
p=d['proposal'];pc=np.array([x['new_coin'] for x in p['pack_coin']]);prices=np.array([x['cents'] for x in p['pack_coin']]);fc=np.array(p['free_bp_by_level']);gg=np.array(p['collection_gates']);gc=np.array(p['collection_coin']);basis,args=inputs()
check('BP original schedule no ad-hoc added coins',args[12].sum()==50 and args[13].sum()==275 and args[14].sum()==5 and prices[4]==999 and pc[4]==0 and not pc.any() and not fc.any() and not gc.any())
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
check('both BP modes compared, previous known portfolio retained',d['search']['period_candidates']>204 and d['winner']=='best_bp')
text=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8')
check('basis conflicts and alignment boundary explicit',all(x in text for x in ['不符清单#4、#5、#6、#8','所有鱼都照常按Point给币','目标金额不乘竿倍率','基础表统一后的值','不是供币对齐已达成','最低Point2','未修改TSV或代码']))
# All captured daily acquisitions obey the reset limits from pinned Bindings.cs.
for key in keys:
 bu=a[key+'__purchases'];delta=np.diff(np.concatenate([np.zeros((len(bu),1,bu.shape[2]),np.int64),bu],axis=1),axis=1)
 dl=np.array([x['daily_limit'] for x in basis['catalog']]);check(key+' supply daily reset limits',np.all(delta[:,:,dl>0]<=dl[dl>0]))
# Base table4/5 content is quoted unchanged, never recomputed for the current-code controls.
base_text=Path(basis['basis_readme']).read_text(encoding='utf-8')
for prefix in ['表4-A','表4-B','表4-C','表5']:
 block=next('## '+x for x in base_text.split('\n## ')[1:] if x.startswith(prefix));check(prefix+' exact delivered excerpt',block in text)
from fishing_basis_sim_20261109 import run_basis
fixture=list(args);fixture[1]=np.tile(np.r_[np.full(4,.25),np.zeros(28)],(8,1));fixture[2]=np.cumsum(fixture[1],axis=1);fixture[2][:,-1]=1
fixture[3]=np.full(32,2,np.int64);fixture[4]=np.ones(32,np.int64);fixture[5]=np.zeros(32,np.int64);fixture[12]=np.zeros(20,np.int64);fixture[13]=np.zeros(20,np.int64);fixture[14]=np.zeros(20,np.int64)
def tiny(policy,cap,q,bonus):
 return run_basis(1,31415,np.array(policy,np.int64),0,*fixture,budget_cents=cap,purchase_quota=q,bp_mode=-1,pack_coins=np.zeros(len(pc),np.int64),free_coins=np.zeros(20,np.int64),graph_gates=gg,graph_coins=np.zeros(4,np.int64),target_mode=1,confirmed_bonus=bonus,daily_limits=np.array([x['daily_limit'] for x in basis['catalog']],np.int64))
q=np.zeros(len(pc),np.int64);q[0]=1;v=tiny([1,0,1,0,1],499,q,1)
check('single rare floor 2x1.2=2 without carry',v[0][0,1]==19 and v[0][0,3]==38)
fixture[5]=np.ones(32,np.int64);q[:]=0;q[3]=1;v0=tiny([3,0,1,0,1],4999,q,0);v1=tiny([3,0,1,0,1],4999,q,1)
check('first bait unchanged by rod bonus',v0[0][0,15]==v1[0][0,15]==4 and v0[0][0,1]==v1[0][0,1])
check('all target fish still point and targets unmultiplied',v1[0][0,3]==v0[0][0,3]*2==v1[0][0,1]*4 and np.array_equal(v0[0][:,4:7],v1[0][:,4:7]))
check('nonnegative extra emission cannot align free lower bound',64*2>d['cases']['free']['reference']['medals'] and d['alignment']['free']['additional_coin_room']<0)
source=ROOT/'正式值_给98_20261109.html'
check('final hash current',hashlib.sha256(source.read_bytes()).hexdigest()==meta['html_sha256'])
errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:external.append(q.url) if not q.url.startswith(('file:','data:')) else None)
 page.goto(source.as_uri(),wait_until='load')
 check('embedded actual model',json.loads(page.locator('#basis-fishing-model').text_content())==d)
 check('seven sections default basis first',page.locator('[role=tab]').count()==7 and page.locator('#panel-basis').is_visible())
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
  for key in meta['panels']:
   page.locator('#tab-'+key).click();page.locator('#panel-'+key).evaluate('(e)=>scrollTo(0,e.offsetTop-70)')
   check(f'{width} {key} body fits and single selected',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('[role=tabpanel]:visible').count()==1)
   if key in ['basis','diff','target','paths','experience','exchange','emission']:
    out=OUT/f'{width}_{key}.png';page.screenshot(path=str(out));shots.append(str(out))
  page.locator('#tab-basis').focus();page.keyboard.press('End');check(str(width)+' keyboard End',page.locator('#panel-emission').is_visible());page.keyboard.press('Home');page.keyboard.press('ArrowRight');check(str(width)+' keyboard arrow',page.locator('#panel-diff').is_visible())
 page.goto(source.as_uri()+'#exchange',wait_until='load');check('exchange deep link',page.locator('#panel-exchange').is_visible())
 page.emulate_media(media='print');check('print all panels',page.locator('[role=tabpanel]:visible').count()==7)
 check('no markdown headings leak into prose',page.locator('p').evaluate_all('(xs)=>xs.every(x=>!/^### /m.test(x.textContent))'))
 check('no empty table cells/external dependency/runtime error',page.locator('td,th').evaluate_all('(xs)=>xs.every(x=>x.textContent.trim())') and not errors and not external)
 browser.close()
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256']}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
