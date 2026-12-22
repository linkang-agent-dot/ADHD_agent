from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json,re
R=Path(__file__).parent;P=R.parents[1];pageant=P/'reports/reference-pageant-proto/index.html';v=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105/v2.5_20261110/钓鱼3749_界面效果图_v2.5_20261110.html')
raw=pageant.read_text(encoding='utf-8-sig');m=re.search(r'const A\s*=\s*',raw);A,_=json.JSONDecoder().raw_decode(raw[m.end():]);keys=['tanchu','biaoti','close','btn_g','btn_o','frame','res','gem','lock','gou','m1','m2','m3','av0','av1','av2','gp_bg','gp_title','gp_name','gp_blue','gp_gold','gp_row','gift','gtime_bg','vbtn'];assets={k:A[k]for k in keys if k in A};(R/'pageant-reusable-assets.json').write_text(json.dumps(assets,ensure_ascii=False),encoding='utf-8')
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':1100,'height':900});p.goto(pageant.as_uri());p.wait_for_timeout(600);keys=p.evaluate('Object.keys(POPS)');print('PAGEANT POPS',keys);p.screenshot(path=str(R/'pageant-reference-main.png'))
 for key in ['rule','short']:
  if key in keys:
   p.evaluate('(key)=>openPop(key)',key);p.wait_for_timeout(300);p.screenshot(path=str(R/('pageant-reference-'+key+'.png')));p.evaluate('closePop()')
 p.goto(v.as_uri());p.wait_for_timeout(500);body=p.locator('body').inner_text();(R/'fishing-v25-text.txt').write_text(body[:18000],encoding='utf-8');print('V25',body[:1800]);p.screenshot(path=str(R/'fishing-v25-reference.png'));b.close()
print('Reusable native image modules',len(assets))
