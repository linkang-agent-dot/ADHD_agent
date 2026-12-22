import json,sys,shutil
from pathlib import Path
from collections import Counter
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
raw=root/'X3_D33_Payment_Report.html'
scratch=Path('D:/CodexEvidence/X3_D33_20261202/headless')
scratch.mkdir(parents=True,exist_ok=True)
file=scratch/raw.name
shutil.copyfile(raw,file)
soup=BeautifulSoup(raw.read_text('utf8'),'html.parser')
g=json.loads(soup.select_one('#evidence').string)
gt=json.loads((root/'ground_truth.json').read_text('utf8'))
assert g==gt
assert len(soup.find_all('img'))==0 and not soup.select('script[src], link[href], iframe, object')
assert g['validation']=={'historic_missing_order_ids':1427,'server_days':1774,'sku_count':19358,'activity_rows':10038,'shared_orders':1714}
for k,co in g['cohorts'].items():
 assert abs(sum(co['cat'].values())-co['total']['rev'])<.01
 assert abs(sum(co['form'].values())-co['total']['rev'])<.01
 assert abs(co['total']['direct']+co['total']['token']-co['total']['rev'])<.01
 assert co['ns']==(30 if k=='historic' else 16)
assert [x['d'] for x in g['cohorts']['complete']['daily']]==list(range(1,34))
assert g['cohorts']['recent']['daily'][-1]['d']==31
c=g['cohorts']['complete']
tests=[]
def check(n,b):
 assert b,n
 tests.append(n)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1000})
 errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(file.as_uri(),wait_until='load')
 check('initial title',page.locator('h1').inner_text().strip().startswith('开服先破冰'))
 check('KPI revenue',page.locator('[data-k=rev] strong').inner_text()==f"${c['total']['rev']:,.0f}")
 check('KPI first purchase',page.locator('[data-k=first] strong').inner_text()==f"{c['window']['firstweek']['first']/c['total']['first']:.1%}")
 nile=c['window']['nile']
 check('KPI Nile share',page.locator('[data-k=nile] strong').inner_text()==f"{(nile['cat']['nile']+nile['cat']['voy'])/nile['rev']:.1%}")
 check('KPI D14',page.locator('[data-k=d14] strong').inner_text()==f"${c['daily'][13]['arpu']:,.2f}")
 check('no app overflow 1440',page.evaluate('document.documentElement.scrollWidth===innerWidth'))
 check('D33 renders and is outside SKU default',page.locator('#line [data-day="33"]').count()==1 and page.locator('#skuSpan').input_value()=='all')
 page.screenshot(path=str(scratch/'desktop.png'))
 page.locator('[data-metric="arppu"]').click()
 check('metric switch',page.locator('button[data-metric="arppu"]').get_attribute('aria-pressed')=='true' and 'USD / 商品买家' in page.locator('#line').inner_text())
 page.locator('#line [data-day="19"]').click()
 check('click linked day',page.locator('#skuSpan').input_value()=='d19' and 'D19 / 16 服' in page.locator('#daydetail').inner_text())
 page.locator('#line [data-day="19"]').focus()
 page.keyboard.press('ArrowRight')
 check('keyboard selected next day',page.locator('#skuSpan').input_value()=='d20')
 page.locator('[data-cohort=recent]').click()
 check('latest cohort is incomplete',page.locator('#line [data-day="33"]').count()==0 and '样本' not in page.locator('#cohortNote').inner_text()[:4] and '16 服' in page.locator('#cohortNote').inner_text())
 page.locator('[data-cohort=complete]').click()
 page.locator('#skuSpan').select_option('all')
 check('SKU buyer rate columns are visible', '付费玩家购买率' in page.locator('#skuTable thead').inner_text() and '商品买家' in page.locator('#goodsScope').inner_text())
 rows=page.locator('#skuTable tbody tr')
 sku=rows.first.locator('td').first.inner_text()
 assert rows.first.locator('td').nth(6).inner_text()==f"{g['skuWindows']['complete']['0']['sku'][sku]:,}"
 check('SKU window dedupe uses independent SQL', rows.first.locator('td').nth(7).inner_text()==f"{g['skuWindows']['complete']['0']['sku'][sku]/g['skuWindows']['complete']['0']['buyers']:.1%}")
 page.locator('#skuSearch').fill('提亚马特')
 check('SKU filter works',page.locator('#skuTable tbody tr').count()>0 and '提亚马特' in page.locator('#skuTable tbody tr').first.inner_text())
 page.locator('#skuSearch').fill('')
 page.locator('#skuCat').select_option('voy')
 check('category filter',all('尼罗航行' in x for x in page.locator('#skuTable tbody tr').all_text_contents()))
 page.locator('#skuCat').select_option('all')
 page.locator('#moreBtn').click()
 check('pagination expands',page.locator('#skuTable tbody tr').count()==42)
 page.locator('#mix summary').click()
 check('first purchase rows available',page.locator('#firstTable tbody tr').count()==12)
 page.locator('#schedule .lane button').filter(has_text='D16–22').click()
 check('planned schedule links day',page.locator('#skuSpan').input_value()=='d16' and 'D16 / 16 服' in page.locator('#daydetail').inner_text())
 page.evaluate("document.getElementById('festival').scrollIntoView({behavior:'instant'})")
 page.screenshot(path=str(scratch/'decision.png'))
 check('no desktop runtime errors',not errors)
 mob=browser.new_page(viewport={'width':520,'height':1000},device_scale_factor=1)
 mo=[];mob.on('pageerror',lambda e:mo.append(str(e)))
 mob.goto(file.as_uri(),wait_until='load')
 check('no app overflow 520',mob.evaluate('document.documentElement.scrollWidth===innerWidth'))
 check('narrow charts scroll independently',mob.locator('#line').evaluate('(el)=>el.scrollWidth>el.parentElement.clientWidth'))
 check('no mobile runtime errors',not mo)
 mob.screenshot(path=str(scratch/'mobile.png'))
 check('offline isolation is complete',file.read_bytes()==raw.read_bytes())
 browser.close()
(root/'audit_result.json').write_text(json.dumps({'passed':True,'tests':tests,'browser_render':[str(scratch/x) for x in ('desktop.png','decision.png','mobile.png')]},ensure_ascii=False,indent=2),encoding='utf8')
print('PASS',len(tests), 'browser/render checks + full imported data / bucket agreement')
