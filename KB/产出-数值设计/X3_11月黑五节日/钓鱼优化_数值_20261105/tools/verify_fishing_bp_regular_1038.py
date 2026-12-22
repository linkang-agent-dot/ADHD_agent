from pathlib import Path
import json,hashlib,shutil
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'收口_20261110/BP常规积分_1038'
def main():
 d=json.loads((O/'BP常规积分模型.json').read_text('utf8'));cs=[]
 def ck(n,b):cs.append({'name':n,'passed':bool(b)})
 ck('eight regular source tasks unchanged',[int(x['ID']) for x in d['regular_tasks']]==[501,502,503,504,505,506,601,602])
 ck('bait is Task440 Score20 with mode0',d['bait_task']['TaskType']==440 and d['bait_task']['Score']==20 and d['bait_task']['Parameter1']==9201070 and d['score_mode']==0)
 ck('20level cumulative threshold36000',len(d['levels'])==20 and d['levels'][0]['total_score']==0 and d['levels'][-1]['total_score']==36000)
 ck('new IDs checked all5refs',len(d['id_audit'])==20 and not any(x['collision'] for x in d['id_audit']))
 for x in d['cases']:
  score=7*x['regular_daily_score']+20*x['bait_used_period'];lv=max(g['level'] for g in d['levels'] if g['total_score']<=score);ck(x['name']+' formula and level',score==x['total_score'] and lv==x['level'])
 p=ROOT/'正式值_给98_20261109.html';soup=BeautifulSoup(p.read_text('utf8'),'html.parser');ck('new BP page model equals source',json.loads(soup.select_one('#bp1038-model').string)==d)
 ck('old BP page marked historical','1038_HISTORY' in (ROOT/'收口_20261109/BP_大富翁对齐_2038/钓鱼BP_单文件.html').read_text('utf8'))
 errors=[];req=[];iso=O/'isolated';iso.mkdir(exist_ok=True);shutil.copy2(O/'BP常规积分_单文件.html',iso/'review.html')
 with sync_playwright() as p0:
  b=p0.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True);page=b.new_page(viewport={'width':1440,'height':1100});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:req.append(r.url) if not r.url.startswith(('file:','data:')) else None)
  page.goto(p.as_uri(),wait_until='load');ck('default BP visible',page.locator('#panel-bp').is_visible());ck('desktop fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path=str(O/'电脑_BP常规积分.png'))
  page.locator('#panel-bp h2').filter(has_text='三类玩家一期').scroll_into_view_if_needed();page.screenshot(path=str(O/'电脑_三类等级.png'))
  for tab in page.get_by_role('tab').all():tab.click();ck('tab '+tab.get_attribute('id'),page.locator('#'+tab.get_attribute('aria-controls')).is_visible())
  page.locator('#tab-bp').click();page.set_viewport_size({'width':390,'height':1000});page.evaluate('window.scrollTo(0,0)');ck('mobile fits',page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path=str(O/'手机_BP常规积分.png'))
  page.goto((iso/'review.html').as_uri(),wait_until='load');ck('isolated singlefile renders',page.locator('table').count()==5);ck('no external images',page.locator('img').evaluate_all('(xs)=>xs.every(x=>x.src.startsWith("data:image/"))'));ck('no pageerrors or external requests',not errors and not req);b.close()
 result={'passed':all(x['passed'] for x in cs),'checks':cs,'scope':'任务积分提案/显式行为算术/最终呈现，非真实玩家满级率或运行验收','html_sha256':hashlib.sha256(p.read_bytes()).hexdigest()};(O/'验证结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'passed':result['passed'],'checks':len(cs),'failed':[x for x in cs if not x['passed']]},ensure_ascii=False))
if __name__=='__main__':main()
