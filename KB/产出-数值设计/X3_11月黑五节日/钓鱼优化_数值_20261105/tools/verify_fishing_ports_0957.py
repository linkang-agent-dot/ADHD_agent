from pathlib import Path
import json,hashlib,shutil
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'收口_20261110/既有配置口_0957'
def main():
 d=json.loads((O/'行号_字段_正式值.json').read_text('utf8'));checks=[]
 def ck(n,b):checks.append({'name':n,'passed':bool(b)})
 vals=d['values'];ck('complete IDs26/27/28 integer34/68/135',[(x['ID'],json.loads(x['value'])[0]['count']) for x in vals[:3]]==[(26,34),(27,68),(28,135)])
 ck('existing source TSV unmodified',hashlib.sha256(Path(d['source_path']).read_bytes()).hexdigest()==d['source_sha256'])
 ck('no conversion or hit row reuse',not d['conversion_fields_selected'] and not d['reuses_26_28_for_hits'])
 final=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(final.read_text('utf8'),'html.parser');ck('main JSON equals handoff',json.loads(soup.select_one('#ports0957-model').string)==d)
 errors=[];requests=[];copy=O/'isolated';copy.mkdir(exist_ok=True);shutil.copy2(O/'既有配置口_单文件.html',copy/'review.html')
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=b.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('file:','data:')) else None)
  page.goto(final.as_uri(),wait_until='load');ck('default shows existing ports',page.locator('#panel-ports0957').is_visible());ck('desktop fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path=str(O/'电脑_六行交接.png'))
  ck('three reward JSON blocks',page.locator('#panel-ports0957 pre').count()==3)
  for tab in page.get_by_role('tab').all():
   tab.click();ck('routes '+tab.get_attribute('id'),page.locator('#'+tab.get_attribute('aria-controls')).is_visible())
  page.locator('#tab-ports0957').click();page.set_viewport_size({'width':390,'height':1000});page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(O/'手机_六行交接.png'));ck('mobile fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.goto((copy/'review.html').as_uri(),wait_until='load');ck('isolated standalone renders three tables',page.locator('table').count()==3);ck('embedded images only',page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/"))'));ck('no JS errors/external requests',not errors and not requests);b.close()
 v={'passed':all(x['passed'] for x in checks),'checks':checks,'html_sha256':hashlib.sha256(final.read_bytes()).hexdigest(),'scope':'六行交接表与呈现，非整期数值对齐/实机验收'};(O/'验证结果.json').write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'passed':v['passed'],'checks':len(checks),'failed':[x for x in checks if not x['passed']]},ensure_ascii=False))
if __name__=='__main__':main()
