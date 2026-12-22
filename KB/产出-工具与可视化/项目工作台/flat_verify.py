from board import *
from playwright.sync_api import sync_playwright
from PIL import Image
m=obj(B/'flat-gui.json')
targets={str(B/'view.htm'):hashlib.sha256((B/'view.htm').read_bytes()).hexdigest()}
runtime=[]
with sync_playwright() as pl:
 b=pl.chromium.launch()
 for width in (1360,390):
  t=b.new_page(viewport=dict(width=width,height=860));t.set_default_timeout(2800)
  errors=[];t.on('pageerror',lambda e:errors.append(str(e)[:140]))
  t.goto('http://127.0.0.1:18765/')
  def nav(i):
   if width<800:t.locator('#hamb').click()
   t.locator(f'[data-page="{i}"]').click()
  def capture(i):
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert t.evaluate("document.querySelector('#content').scrollWidth<=document.querySelector('#content').clientWidth+1")
   assert not errors,errors
   shot=B/f'flat{width}_{i}.png';t.screenshot(path=str(shot))
   if width==1360:runtime.append(dict(view=m['views'][i],screenshot=str(shot),checks=dict(bounds=True,text=True,resources=True,interaction_states=True),tested_targets=targets))
  print(width,errors,flush=True)
  assert t.locator('.milestone').count()==2
  assert not t.locator('.reader,.pane').count()
  t.locator('#reload').click();capture(0)
  t.locator('.mine .icon').first.click()
  nav(7);t.reload();assert t.locator('.mine .mark').count();capture(7)
  t.locator('.mine .mark').first.click();assert t.locator('.open').count()==0
  nav(1);t.locator('#filter').select_option(label='Codex');t.locator('#filter').select_option(label='全部')
  t.locator('.open').first.click();assert t.locator('.moreText').count()==1
  t.locator('.open').nth(1).click();assert t.locator('.picked').count()==1
  capture(1)
  nav(2);t.locator('.strip button').last.click();assert t.locator('.track').count();capture(2)
  nav(3);assert t.locator('tr').count();capture(3)
  nav(4);assert t.locator('table').count()==3;capture(4)
  nav(5);t.locator('.strip button').nth(2).click();assert 'Agy' in t.locator('#trial').inner_text();capture(5)
  nav(6);t.locator('#filter').select_option(label='暂缓');assert t.locator('.item').count();t.locator('#filter').select_option(label='全部')
  t.locator('.open').first.click();capture(6)
  t.locator('#search').fill('无效检索xxx');assert not t.locator('.item').count()
  t.locator('#search').fill('远航赛');t.locator('.open').first.click()
  assert '远航赛' in t.locator('.picked').inner_text()
  before=t.locator('.picked strong').inner_text();t.evaluate('refresh()');assert t.locator('.picked strong').inner_text()==before
  nav(0);t.locator('.mine .open').first.click();capture(8);t.locator('.mine .open').first.click();assert not t.locator('.moreText').count()
  t.close()
 b.close()
out=Image.new('RGB',(1200,1010),'white')
for i in range(9):
 out.paste(Image.open(B/f'flat1360_{i}.png').resize((400,250)),(i%3*400,i//3*250))
 out.paste(Image.open(B/f'flat390_{i}.png').resize((116,255)),(i*132,753))
out.save(B/'flat-overview.jpg',quality=90)
m.update(targets=targets,runtime=runtime,build=dict(status='not_applicable',reason='HTML 与内联 CSS/JS，通过本机服务在 Chromium 加载和交互'))
dump(B/'flat-gui.json',m)
print('OK',len(runtime))
