"""Focused source/number checks and fresh final-file browser rendering."""
from pathlib import Path
import json,hashlib,math,shutil
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/排行榜_P2投放_2047'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 d=json.loads((OUT/'排行榜模型.json').read_text('utf8'));meta=json.loads((OUT/'生成记录.json').read_text('utf8'));paths=d['paths'];src=d['source'];checks=[];shots=[]
 def ck(n,v):checks.append({'name':n,'passed':bool(v)})
 ck('common marker and no configuration writes',d['coin_usd']==.048 and d['diamond_per_usd']==500 and not d['configuration_written'] and d['daily_skin']['duplicate_diamonds']==50*500)
 ck('four branch key-domain audits',len(src['id_audit'])==24 and {x['branch'] for x in src['id_audit']}=={'dev','dev_festival','dev_festival_11','qa'} and all(not x['collision'] for x in src['id_audit']))
 ck('candidate selection scope',paths['candidate_policies_per_budget']==80 and paths['screen_players']==64 and paths['validation_players']==1024 and len(paths['screen'])==160)
 for name,v in paths['routes'].items():
  best=max(v['by_bp_mask'].values(),key=lambda x:x['ordinary_score']);ck(name+' chosen optimal is compared best',v['candidate_optimal']==best)
  for label in ['general','candidate_optimal']:
   x=v[label];key='general_threshold' if label=='general' else 'optimal_threshold';ck(name+label+' budget, USD and threshold',x['cash']<=v['cap'] and math.isclose(x['score_usd'],x['ordinary_score']*.048) and v[key]==math.ceil(x['ordinary_score']/10)*10 and math.isclose(sum(z['price']*z['mean_count'] for z in x['purchases']),x['cash'],abs_tol=1e-8) and math.isclose(sum(x['daily_score']),x['ordinary_score'],abs_tol=1e-8))
 ck('actual BP alternatives chosen',paths['routes']['daily']['candidate_optimal']['mask']==2 and paths['routes']['overall']['candidate_optimal']['mask']==3)
 ck('raw point excludes target currencies',paths['score_not_currency'] and paths['daily_requires_new_accumulate_mode'] and 'excludes target coins' in paths['rank_score'])
 for x in src['code']:ck('frozen source '+Path(x['path']).name,sha(Path(x['snapshot']))==x['sha256'])
 ck('inputs/replay unchanged since simulation',sha(ROOT/'收口_20261109/基础表统一重算_1846/基础表输入.json')==paths['basis_inputs_sha256'] and sha(ROOT/'收口_20261109/BP_大富翁对齐_2038/BP模型.json')==paths['bp_model_sha256'] and sha(ROOT/'tools/fishing_rank_replay_20261110.py')==paths['replay_sha256'])
 mainp=ROOT/'正式值_给98_20261109.html';solo=OUT/'排行榜_单文件.html';soup=BeautifulSoup(mainp.read_text('utf8'),'html.parser');md=(OUT/'排行榜方案.md').read_text('utf8');embedded=json.loads(soup.select_one('#fishing-emission-budget-combined').string)
 ck('main model bound and original policies retained',embedded['rank_proposal']==d and embedded['auto_rod_policy']['status'] and soup.select_one('#panel-retake') is not None)
 ck('13 preceding panels unchanged',len(meta['unchanged_previous_panels'])==13 and all(hashlib.sha256(str(soup.select_one('#'+i)).encode()).hexdigest()==h for i,h in meta['unchanged_previous_panels'].items()))
 ck('MD section in canonical',md in (ROOT/'正式值_给98_20261109.md').read_text('utf8'))
 ck('final file hashes',sha(mainp)==meta['html_sha256'] and sha(solo)==meta['standalone_sha256'] and sha(OUT/'排行榜模型.json')==meta['model_sha256'] and sha(OUT/'排行榜方案.md')==meta['md_sha256'])
 isolated=OUT/'隔离验收';isolated.mkdir(exist_ok=True);copy=isolated/'rank.html';shutil.copy2(solo,copy);errors=[];external=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1100});page.goto(mainp.as_uri()+'#rank');ck(str(width)+' rank route and page width',page.locator('#panel-rank').is_visible() and page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));shot=OUT/f'{width}_排行榜主文档.png';page.screenshot(path=str(shot));shots.append(str(shot))
   for tab in page.locator('[role=tab]').all():
    tab.click();ck(str(width)+tab.get_attribute('id')+' navigation',page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   page.goto(copy.as_uri());ck(str(width)+' isolated standalone',json.loads(page.locator('#fishing-rank-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('img:not([src^="data:"])').count()==0)
   for word,label in [('一般／最优门槛对照','门槛'),('5. 组件','组件')]:
    page.get_by_role('heading').filter(has_text=word).evaluate('(e)=>scrollTo(0,e.offsetTop-15)');shot=OUT/f'{width}_排行榜{label}.png';page.screenshot(path=str(shot));shots.append(str(shot))
  page.goto(mainp.as_uri());page.emulate_media(media='print');ck('14 print panels visible',page.locator('[role=tabpanel]:visible').count()==14);browser.close()
 ck('no external requests or JS errors',not errors and not external)
 result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':sha(mainp),'standalone_sha256':sha(solo),'model_sha256':sha(OUT/'排行榜模型.json')};(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':shots},ensure_ascii=False));return result['passed']
if __name__=='__main__':raise SystemExit(0 if main() else 1)
