from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
with sync_playwright() as pl:
 b=pl.chromium.launch(channel='msedge',headless=True)
 for width in [1360,390]:
  p=b.new_page(viewport=dict(width=width,height=930))
  p.on('pageerror',lambda e:print(e))
  p.goto(next(Path.cwd().glob('*.html')).as_uri())
  p.set_default_timeout(2500)
  print(p.locator('#split').inner_text(),p.evaluate('document.body.scrollWidth'))
  p.screenshot(path=f'{width}.png')
  im=Image.open(f'{width}.png');im.thumbnail((800,580));im.save(f'check{width}.png')
  assert p.locator('#scores tbody tr').count()==29
  p.get_by_text('W2',exact=True).click()
  assert '65.4%' in p.locator('#split').inner_text()
  p.select_option('#project','X3');p.select_option('#metric','4')
  p.locator('#scores button').first.click()
  print(p.locator('#count').inner_text())
  p.click('#reset');assert p.locator('#scores tbody tr').count()==8
 b.close()
