"""Scoped source/math/feedback/browser acceptance for the unapproved puzzle proposal."""
from pathlib import Path
import json,hashlib,subprocess,numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/活跃拼图_2001'
d=json.loads((OUT/'活跃拼图模型.json').read_text(encoding='utf-8'));meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));a=np.load(OUT/'拼图联动总账.npz');bpath=Path(d['basis_model']);basis=json.loads(bpath.read_text(encoding='utf-8'));checks=list(d['checks']);shots=[]
def check(name,ok):checks.append({'name':name,'passed':bool(ok)})
check('baseline model immutable binding',hashlib.sha256(bpath.read_bytes()).hexdigest()==d['basis_model_sha256'])
check('proposal implementation binding',all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in d['implementation_sha256'].items()))
check('proposal is not config release',not d['configuration_written'] and d['status']=='PROPOSAL_ONLY_NOT_CONFIGURED')
check('source row counts and chain',len(d['source']['ActvPuzzle__ActvPuzzleTask'])==25 and len(d['source']['ActvPuzzle__ActvPuzzleReward'])==11 and d['source']['ActvOnline__ActvOnline'][0]['ActvType']=='18')
check('source purchase and skip facts',sum(x.get('FinishCost')=='1500' for x in d['source']['ActvPuzzle__ActvPuzzleTask'])==23 and d['source']['ActvPuzzle__ActvPuzzleTask'][-1]['TaskType']=='901' and d['source']['ActvPuzzle__ActvPuzzleTask'][-1]['Parameter1']=='105')
check('gross supply pair exact same tier',all(x['cash_cents']==999 and x['units']==50 and x['diamond']==5000 and x['vip']==50 for x in d['source']['gross_supply_pair']))
for name,h in d['source']['source_sha256'].items():
 raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',d['source']['commit']+':gdconfig/tsv/'+name+'.tsv']);check('source '+name,hashlib.sha256(raw).hexdigest()==h)
prices=np.array([x['cents'] for x in basis['basis']['catalog']]);base=np.load(bpath.with_name('基础表逐批总账.npz'))
for key,z in d['cases'].items():
 s=a[key+'__stats'];pd=a[key+'__puzzle_daily'];bu=a[key+'__purchases'];w=a[key+'__wallet'];end=pd[:,-1];full=end[:,3];diff=w[:,-1]-base[key+'__wallet'][:,-1]
 check(key+' same cash and no new price',np.array_equal(s[:,0],base[key+'__stats'][:,0]) and np.array_equal(s[:,0],bu[:,-1]@prices))
 check(key+' every reward granted once',np.all(end[:,0]<=25) and np.all(end[:,1]<=10) and np.all(end[:,2]<=40) and np.array_equal(end[:,2],end[:,0]+end[:,1]+5*full) and np.all(np.diff(pd[:,:,:4],axis=1)>=0))
 check(key+' full after5logins and qualifying purchase',not pd[:,:4,3].any() and np.all(full<=np.any((bu[:,-1]>0)&(prices>=499),axis=1)))
 check(key+' no unearned full reward material',np.isclose(z['card'],full.mean()) and np.isclose(z['universal_token'],full.mean()*2) and np.isclose(z['diamond'],full.mean()*5000))
 value=diff*.048+full*30
 check(key+' incremental value no double counting',np.isclose(value.mean(),z['additional_value']) and np.isclose(diff.mean(),z['added_game_coin']))
 if z['incremental_reward_over_route_cash'] is not None:check(key+' correct extra reward ratio',np.isclose(z['incremental_reward_over_route_cash'],value.mean()/(s[:,0].mean()/100)))
check('ROI source and proposal boundaries documented',all(x in (OUT/'活跃拼图方案.md').read_text(encoding='utf-8') for x in ['没有“消耗铲子掉拼图块”','不是整活动','23','dev/df/qa','1500','钓鱼卡仍按已定20张满级','linkang-43','未重做全局选优']))
errors=[];external=[];source=ROOT/'正式值_给98_20261109.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda q:external.append(q.url) if not q.url.startswith(('file:','data:')) else None)
 page.goto(source.as_uri(),wait_until='load');combined=json.loads(page.locator('#fishing-puzzle-combined').text_content());check('combined baseline unchanged',combined['basis']==basis and combined['puzzle']==d);check('eight panels',page.locator('[role=tab]').count()==8)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000})
  for key in meta['panels']:
   page.locator('#tab-'+key).click();page.locator('#panel-'+key).evaluate('(e)=>scrollTo(0,e.offsetTop-70)');check(f'{width} {key} fits and one selected',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('[role=tabpanel]:visible').count()==1)
   if key=='puzzle':out=OUT/f'{width}_combined_puzzle.png';page.screenshot(path=str(out));shots.append(str(out))
  page.goto((OUT/'活跃拼图_单文件.html').as_uri());check(str(width)+' standalone model',json.loads(page.locator('#fishing-puzzle-model').text_content())==d);check(str(width)+' standalone fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));out=OUT/f'{width}_standalone.png';page.screenshot(path=str(out));shots.append(str(out));page.goto(source.as_uri())
 page.goto(source.as_uri()+'#puzzle');check('deep link puzzle',page.locator('#panel-puzzle').is_visible());page.emulate_media(media='print');check('print eight panels',page.locator('[role=tabpanel]:visible').count()==8)
 check('no markdown/external/runtime problems',page.locator('p').evaluate_all('(xs)=>xs.every(x=>!/^### /m.test(x.textContent))') and not errors and not external);browser.close()
check('canonical and copies byte-identical',source.read_bytes()==(OUT/'钓鱼数值_含活跃拼图_审稿.html').read_bytes())
check('final HTML binding',hashlib.sha256(source.read_bytes()).hexdigest()==meta['html_sha256'])
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256']};(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':len(shots)},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
