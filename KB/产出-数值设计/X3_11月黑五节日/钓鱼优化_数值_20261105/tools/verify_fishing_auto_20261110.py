"""Verify analytical coupling, saved paired paths and effective final document rows."""
from pathlib import Path
import json,hashlib,re
import numpy as np
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/最高竿自动逐条_2039';d=json.loads((OUT/'自动竿模型.json').read_text(encoding='utf-8'));checks=[];shots=[]
def ck(n,v):checks.append(dict(name=n,passed=bool(v)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ck('effective single auto only',d['auto_count_per_settlement']==1 and d['auto_continuous'] and d['skip_animation'] and not d['lower_rods_changed'] and not d['configuration_written'])
ck('ordinary2 target1 first1',d['point_multiplier']==2 and d['target_multiplier']==d['first_reward_multiplier']==1)
for farm,f in d['farms'].items():
 ck(farm+' same source additive formula',np.isclose(f['auto_coin'],2*f['point']+f['hit']+f['complete']) and np.isclose(f['auto_coin']-f['free_coin'],f['point']) and f['auto_coin']>=f['free_coin'] and np.isclose(f['auto_usd'],f['auto_coin']*.048))
ck('main EV and return',np.isclose(d['farms']['21760001']['auto_coin'],8.46864) and np.isclose(d['farms']['21760001']['auto_usd'],.40649472) and np.isclose(d['farms']['21760001']['auto_usd']/(4.99/25),2.0365466933867737))
for x in d['levels']:ck('Lv'+str(x['level'])+' not below same free',np.isclose(x['auto_coin'],2*x['free_point']+x['hit']+x['complete']) and x['auto_coin']>=x['free_coin'])
for x in d['costs']:ck(x['sku']+' gross return',np.isclose(x['auto_return'],.40649472/(x['cash']/x['bait'])))
raw=json.loads((ROOT/'基础收益表_20261109/data/newplayer.json').read_text(encoding='utf-8'))
for x in d['newplayer']:
 q=raw['免费竿'][str(x['n'])];ck('newN'+str(x['n']),np.isclose(x['auto_coin_per_bait'],(2*q['point']+q['hit']+q['comp'])/x['n']) and x['auto_coin_per_bait']>=x['free_coin_per_bait'])
z=np.load(OUT/'逐条配对验证.npz')
for key in ['stats','days','purchases']:ck(key+' auto exactly manual',np.array_equal(z['new_auto_'+key],z['old_manual_'+key]))
for rod in [1,2]:ck('lower rod'+str(rod)+' unchanged',np.array_equal(z['rod'+str(rod)+'_old_stats'],z['rod'+str(rod)+'_new_stats']))
a=z['new_auto_stats'];b=z['no_bonus_stats'];ck('paired x2 only ordinary',np.array_equal(a[:,3],b[:,3]*2) and np.array_equal(a[:,4:7],b[:,4:7]) and np.array_equal(a[:,15],b[:,15]) and np.all(a[:,2]>=b[:,2]))
ck('all recorded checks passed',all(x['passed'] for x in d['paired_checks']))
ck('frozen original basis/emission',sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json')==d['basis_model_sha256']=='fad6649c37e96e865b77d473a6ff923926c25895e97e18863f8730cfae7f448d' and sha(ROOT/'收口_20261109/统一币价与投放_2020/反推共享预算候选.json')==d['emission_model_sha256']=='df6b881cfb411aa6e330f826e1516c1536b9e2f2db17d0aed6796a0ce0a0efe6')
main=ROOT/'正式值_给98_20261109.html';solo=OUT/'最高竿自动逐条_单文件.html';s=BeautifulSoup(main.read_text(encoding='utf-8'),'html.parser');basis=s.select_one('#panel-basis');rows=[tr for tr in basis.find_all('tr') if '最高竿·自动（新设计，逐条）' in tr.get_text()];ck('two active automatic rows no50 row',len(rows)==2 and not any('跳过动画竿（50条/批）' in tr.get_text() for tr in basis.find_all('tr')))
ck('new player and perlevel headers automatic',not any('跳过动画竿同N' in th.get_text() or '合计（跳过动画竿×50）' in th.get_text() for th in basis.find_all('th')))
ck('explicit old downstream bounds',len(s.select('.auto-supersession-note'))==9 and s.select_one('#auto-policy-note') is not None)
text=(ROOT/'正式值_给98_20261109.md').read_text(encoding='utf-8');ck('MD historical8.17 clarified','旧50批实现的历史值：最高竿按×2约8.17' in text and '现配置下买竿不多给币：跳过动画竿反而' not in text)
errors=[];external=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':1100});page.goto(main.as_uri()+'#auto');page.reload();ck(str(width)+' model embedded',json.loads(page.locator('#fishing-emission-budget-combined').text_content())['auto_rod_policy']==d)
  for tab in page.locator('[role=tab]').all():
   tab.click();ck(str(width)+' '+tab.get_attribute('id'),page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('#tab-auto').click();page.evaluate('scrollTo(0,0)');shot=OUT/f'{width}_自动竿主文档.png';page.screenshot(path=str(shot));shots.append(str(shot))
  page.goto(solo.as_uri());ck(str(width)+' standalone fits and matches',json.loads(page.locator('#fishing-auto-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('h3').filter(has_text='1. 同一底数').evaluate('(e)=>scrollTo(0,e.offsetTop-20)');shot=OUT/f'{width}_自动单饵对照.png';page.screenshot(path=str(shot));shots.append(str(shot))
 page.goto(main.as_uri());page.emulate_media(media='print');ck('thirteen print panels',page.locator('[role=tabpanel]:visible').count()==13);browser.close()
ck('no external/JS issues',not errors and not external);meta=json.loads((OUT/'生成记录.json').read_text(encoding='utf-8'));ck('final actual hashes',sha(main)==meta['html_sha256'] and sha(solo)==meta['standalone_sha256']);ck('MD proposal intact',(OUT/'自动竿方案.md').read_text(encoding='utf-8') in text)
result=dict(passed=all(x['passed'] for x in checks),checks=checks,screenshots=shots,html_sha256=sha(main),standalone_sha256=sha(solo),model_sha256=sha(OUT/'自动竿模型.json'));(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':shots},ensure_ascii=False));raise SystemExit(0 if result['passed'] else 1)
