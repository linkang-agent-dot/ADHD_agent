"""Scoped daily-pack ledger and final-file browser acceptance; no config mutations."""
from pathlib import Path
import json, hashlib, subprocess
import numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/每日礼包_活跃增强_2001'
checks=[];shots=[]
def check(name,ok): checks.append({'name':name,'passed':bool(ok)})
m=json.loads((OUT/'温和20/每日礼包模型.json').read_text(encoding='utf-8'))
s=json.loads((OUT/'每日礼包模型.json').read_text(encoding='utf-8'))
meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'))
for filename,h in m['source_sha256'].items():
 raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',m['source_commit']+':gdconfig/tsv/'+filename+'.tsv'])
 check('source '+filename,hashlib.sha256(raw).hexdigest()==h)
check('source exact families',[[x['sku'] for x in m['source'][g]['packs']] for g in ['3011','3012','3013']]==[[str(x) for x in range(n,n+5)] for n in [800050,800055,800060]])
check('P2 terminal award unchanged',m['source']['3012']['final_content']['9201070']==125 and m['p2_final_bait_old_new']==[125,125])
check('P3 pure hero excluded',all('9201070' not in x['content'] for x in m['source']['3013']['packs']))
check('three discrepant packs deferred',len(m['random_supply_branch_conflict'])==3 and all(x['df11_direct_bait']==0 for x in m['random_supply_branch_conflict']))
for model,folder,pct,gem in [(m,OUT/'温和20',120,68),(s,OUT,140,36)]:
 a=np.load(folder/'每日礼包四情景总账.npz');cat=model['catalog'];prices=np.array([x['cents'] for x in cat])
 check(str(pct)+' ten SKU amounts',len(model['proposal'])==10 and all(x['new_bait']==x['old_bait']*pct//100 and x['new_diamond']==x['old_diamond']*gem//100 for x in model['proposal']))
 check(str(pct)+' no configuration written',not model['configuration_written'] and model['coin_usd']==.048)
 ev=np.array(model['basis_table4_steady_bait_usd'])
 for row in model['proposal']:
  check(str(pct)+' '+row['sku']+' ROI math',np.allclose(row['subtotal_roi_new'],(ev*row['new_bait']+row['new_diamond']/500)/(row['cents']/100)))
 for key,z in model['cases'].items():
  for variant,v in z['variants'].items():
   prefix=key+'__'+variant+'__';st=a[prefix+'stats'];days=a[prefix+'days'];bu=a[prefix+'purchases'];pd=a[prefix+'puzzle_daily'];gift=a[prefix+'final_daily_gift'];wallet=a[prefix+'wallet']
   tag=str(pct)+' '+key+' '+variant
   check(tag+' cash purchases',np.array_equal(st[:,0],bu[:,-1]@prices) and np.isclose(v['cash'],st[:,0].mean()/100))
   check(tag+' bait conserved',np.allclose(st[:,1]+st[:,17],days[:,:,3:7].sum(axis=(1,2))+pd[:,-1,2]+gift[:,-1]))
   check(tag+' award once after buy all',np.all((gift==0)|(gift==125)) and not gift[:,:4].any() and np.array_equal(gift[:,-1]>0,(bu[:,-1,22:27]>=1).all(axis=1)))
   check(tag+' five SKU unlock',all(not bu[:,:i,22+i].any() for i in range(1,5)))
   check(tag+' daily and deferred limits',np.all(np.diff(np.concatenate([np.zeros((len(st),1,len(cat)),dtype=int),bu],axis=1),axis=1)[:,:,14:18]<=1) and not bu[:,:,19:22].any())
   diamond=bu[:,-1]@np.array([x['diamond'] for x in cat])
   if variant.endswith('new'):
    for j in list(range(14,19))+list(range(22,27)):diamond-=bu[:,-1,j]*(cat[j]['diamond']-cat[j]['diamond']*gem//100)
   known=diamond/500+wallet[:,-1]*.048+pd[:,-1,3]*30
   check(tag+' known subtotal not double counted',np.isclose(known.mean(),v['known_value']) and np.isclose(wallet[:,-1].mean(),v['coin']) and np.isclose(st[:,1].mean(),v['fish']))
  for mode in ['base','puzzle']:
   pre=key+'__'+mode
   check(str(pct)+' '+pre+' same purchase cash',np.array_equal(a[pre+'_old__purchases'],a[pre+'_new__purchases']))
   if key in ['free','bp']:check(str(pct)+' '+pre+' controls unchanged',np.array_equal(a[pre+'_old__stats'],a[pre+'_new__stats']))
own=m['cases']['own_seven']['variants'];strong=s['cases']['own_seven']['variants']
check('20 percent no new full prize in own-seven',own['puzzle_old']['puzzle_completion_rate']==own['puzzle_new']['puzzle_completion_rate']==0)
check('40 percent threshold jump explicit',strong['puzzle_old']['puzzle_completion_rate']==0 and strong['puzzle_new']['puzzle_completion_rate']==1 and .19<strong['puzzle_new']['known_value']/strong['puzzle_old']['known_value']-1<.21)
errors=[];external=[];source=ROOT/'正式值_给98_20261109.html'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100 if width==1440 else 1000});page.goto(source.as_uri())
  embedded=json.loads(page.locator('#fishing-daily-combined').text_content());check(str(width)+' final model',embedded['daily']=={'recommended':m,'alternative':s})
  check(str(width)+' nine panels',page.locator('[role=tab]').count()==9)
  for key in meta['panels']:
   page.locator('#tab-'+key).click();check(str(width)+' '+key+' fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('[role=tabpanel]:visible').count()==1)
  page.goto(source.as_uri()+'#daily');check(str(width)+' deep link',page.locator('#panel-daily').is_visible());page.locator('#panel-daily').evaluate('(e)=>scrollTo(0,e.offsetTop-75)')
  path=OUT/f'{width}_combined_daily.png';page.screenshot(path=str(path));shots.append(str(path))
  page.locator('#tab-daily').focus();page.keyboard.press('ArrowRight');check(str(width)+' keyboard',page.locator('#panel-paths').is_visible())
  page.goto((OUT/'每日礼包_单文件.html').as_uri());check(str(width)+' standalone model',json.loads(page.locator('#fishing-daily-model').text_content())=={'recommended':m,'alternative':s});check(str(width)+' standalone fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  path=OUT/f'{width}_standalone_daily.png';page.screenshot(path=str(path));shots.append(str(path))
 page.goto(source.as_uri());page.emulate_media(media='print');check('print nine panels',page.locator('[role=tabpanel]:visible').count()==9);browser.close()
check('no browser errors or external files',not errors and not external)
check('final canonical copy',source.read_bytes()==(OUT/'钓鱼数值_含每日礼包_审稿.html').read_bytes())
check('final generated checksum',hashlib.sha256(source.read_bytes()).hexdigest()==meta['html_sha256'])
result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':meta['html_sha256'],'simulated_player_paths':2*7*4*2048}
(OUT/'核对结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':shots},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
