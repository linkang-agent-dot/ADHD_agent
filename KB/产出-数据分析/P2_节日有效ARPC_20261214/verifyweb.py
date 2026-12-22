from pathlib import Path as P
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width in [1400,390]:
  p=b.new_page(viewport={'width':width,'height':940});errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.goto(P('P2-X3研究.html').resolve().as_uri())
  assert p.locator('#rank tbody tr').count()==29,errors
  p.screenshot(path=f'web{width}.png',full_page=True)
  a=Image.open(f'web{width}.png');a.thumbnail((630,1450));a.save(f'preview{width}.png')
  for j in range(7):p.select_option('#tier',index=j);assert 'NaN' not in p.inner_text('body')
  p.click('#seg button:last-child');assert '6.5%' in p.inner_text('#funnel')
  for j,n in enumerate([29,21,8]):
   p.locator('#games button').nth(j).click();assert p.locator('#rank tbody tr').count()==n
   for i in range(4):p.select_option('#sorter',index=i)
  p.click('#variants button:first-child');assert not p.inner_text('#demoText');p.click('#variants button:last-child');assert '3 次' in p.inner_text('#demoText')
  p.fill('#stock','5');assert not p.inner_text('#demoText');p.fill('#cost','7');assert '1 次' in p.inner_text('#demoText')
  for v in p.locator('summary').all():v.click()
  print(width,errors,p.evaluate('document.documentElement.scrollWidth'),p.inner_text('#ratio'))
  assert not errors and p.evaluate('document.documentElement.scrollWidth')==width
 b.close()
