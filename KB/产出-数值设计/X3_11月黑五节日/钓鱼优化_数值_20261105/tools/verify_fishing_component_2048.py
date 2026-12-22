"""Component source/forecast arithmetic and fresh standalone/main rendering."""
from pathlib import Path
import json,hashlib,math,shutil
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/组件定价_2048'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 d=json.loads((OUT/'组件定价模型.json').read_text('utf8'));meta=json.loads((OUT/'生成记录.json').read_text('utf8'));checks=[];shots=[]
 def ck(n,v):checks.append({'name':n,'passed':bool(v)})
 p=d['p2_reference'];f=d['forecasts'];ck('common X3 coin unchanged',d['coin_usd']==.048 and not d['configuration_written']);ck('P2 two material yardsticks agree',math.isclose(p['marker_coin_usd'],1/28) and p['secondary_marker_coin_usd']==p['marker_coin_usd'])
 for x in p['components']:ck(x['item']+' prices/rates',x['price']==5000 and x['limit']==1 and math.isclose(x['rate_among_exchange_users'],x['users']/3390) and math.isclose(x['p2_store_marker_cost_usd'],5000/28) and x['x3_same_marker_price']==3720 and x['p2_item_valuation_usd']==40)
 pairs=d['warehouse']['p2_price_pairs']['data'];ck('historical pairs prices',all(any(x['asset_id']==i and x['observed_unit_price']==v and x['events']>0 for x in pairs) for i,v in [('11119595',5000),('11119599',5000),('11116305',56),('11116391',28)]))
 ck('P2 exact total not partial',[(x['users'],x['quantity']) for x in p['components']]==[(24,24),(42,42),(147,147)] and p['exchange_users']==3390)
 ck('city actual transaction count/value/base',d['city_sales']['buyers']==61 and d['city_sales']['orders']==61 and math.isclose(d['city_sales']['revenue'],61*99.99) and d['city_sales']['payers']==6233)
 for price,key in [(19.99,'price_19'),(49.99,'price_49')]:
  x=f[key];ck(key+' conditional scenario',x['price']==price and x['expected_units']==[round(f['reference_payers']*f['source_19_first7_rate']*k) for k in x['transfer_factor']])
 ck('store not cash forecast',f['shop']['reference_exchange_users']==1000 and all(math.isclose(a,b) for a,b in zip(f['shop']['expected_units_by_component'],[24000/3390,42000/3390])) and f['rank']['cash_sales']==0 and f['rank']['awards_per_cross_group']==2)
 ck('recommendation remains pending',d['recommendation']=='RANK_TOP1_ONLY_PENDING' and d['status'].endswith('NOT_CONFIGURED'))
 for n,q in d['warehouse'].items():
  sql=OUT/'sql'/(n+'.sql');ck(n+' raw result audit',sql.exists() and q['audit']['sql_sha256']==hashlib.sha256(sql.read_text('utf8').encode()).hexdigest() and q['audit']['sql_file_sha256']==sha(sql) and q['row_count']==len(q['data']) and q['row_count']<5000)
 ck('scope supplied',(OUT/'口径统一.md').exists())
 mainp=ROOT/'正式值_给98_20261109.html';solo=OUT/'组件定价_单文件.html';rank=ROOT/'收口_20261109/排行榜_P2投放_2047/排行榜_单文件.html';md=(OUT/'组件定价分析.md').read_text('utf8')
 ck('final actual SHA binding',sha(solo)==meta['html_sha256'] and sha(mainp)==meta['main_sha256'] and sha(rank)==meta['rank_sha256'] and sha(OUT/'组件定价模型.json')==meta['model_sha256'] and sha(OUT/'组件定价分析.md')==meta['md_sha256'])
 soup=BeautifulSoup(mainp.read_text('utf8'),'html.parser');embedded=json.loads(soup.select_one('#fishing-emission-budget-combined').string);ck('main/rank component model bound',embedded['rank_proposal']['component_proposal']==d and embedded['rank_proposal']['paths']['routes']['overall']['optimal_threshold']==11460)
 ck('old blanket no-components default removed','默认推荐本期不加' not in soup.select_one('#panel-rank').get_text() and '建议本期先选方案2' in soup.select_one('#panel-rank').get_text())
 isolated=OUT/'隔离验收';isolated.mkdir(exist_ok=True);copy=isolated/'component.html';shutil.copy2(solo,copy);errors=[];external=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:external.append(r.url) if not r.url.startswith(('file:','data:')) else None)
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1100});page.goto(copy.as_uri());ck(str(width)+' isolated matches/fits',json.loads(page.locator('#component-model').text_content())==d and page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('img:not([src^="data:"])').count()==0)
   page.get_by_role('link',name='直接看三方案').click();ck(str(width)+' choice no sideways scroll',page.locator('.component-choice-table').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'));shot=OUT/f'{width}_组件三方案.png';page.screenshot(path=str(shot));shots.append(str(shot));page.locator('details.component-evidence summary').click();ck(str(width)+' evidence expands',page.get_by_role('heading',name='P2到底怎么卖，卖了多少').is_visible());page.get_by_role('heading',name='X3的$99.99主城包，具体是哪一个').evaluate('(e)=>scrollTo(0,e.offsetTop-15)');shot=OUT/f'{width}_真实销量.png';page.screenshot(path=str(shot));shots.append(str(shot))
   page.goto(mainp.as_uri()+'#rank');page.get_by_role('link',name='直接看三方案').click();ck(str(width)+' main jump preserves rank',page.locator('#panel-rank').is_visible() and page.locator('[role=tabpanel]:visible').count()==1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  browser.close()
 ck('no network/JS errors',not errors and not external)
 result={'passed':all(x['passed'] for x in checks),'checks':checks,'screenshots':shots,'html_sha256':sha(solo),'main_sha256':sha(mainp),'model_sha256':sha(OUT/'组件定价模型.json')};(OUT/'验收结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']],'screenshots':shots},ensure_ascii=False));return result['passed']
if __name__=='__main__':raise SystemExit(0 if main() else 1)
