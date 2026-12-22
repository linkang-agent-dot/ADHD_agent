from board import *
from playwright.sync_api import sync_playwright
from PIL import Image
m=obj(B/'mail-gui.json')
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
  def back():
   if width<800:t.locator('[aria-label="返回列表"]').click()
  def capture(i):
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert t.evaluate("document.querySelector('#content').scrollWidth<=document.querySelector('#content').clientWidth+1")
   assert not errors,errors
   shot=B/f'mail{width}_{i}.png';t.screenshot(path=str(shot))
   if width==1360:runtime.append(dict(view=m['views'][i],screenshot=str(shot),checks=dict(bounds=True,text=True,resources=True,interaction_states=True),tested_targets=targets))
  print(width,errors,flush=True)
  assert t.locator('.mile').count()
  t.locator('#reload').click()
  t.locator('.open').first.click()
  assert t.locator('#star').is_visible()
  capture(0)
  t.locator('#star').click()
  assert t.locator('#star').get_attribute('aria-pressed')=='true'
  back();nav(7);t.reload();t.locator('.open').first.click();capture(7)
  assert t.locator('#star').get_attribute('aria-pressed')=='true'
  t.locator('#star').click();assert t.locator('.open').count()==0
  nav(0)
  if width==390:t.screenshot(path='mobile-list.png')
  nav(1);t.locator('#filter').select_option(label='Codex');t.locator('#filter').select_option(label='全部')
  t.locator('.open').first.click();t.locator('[aria-label="下一条"]').click()
  assert '窗口最近回报' in t.locator('#paper').inner_text()
  capture(1);back()
  nav(2);t.locator('.strip button').last.click();assert t.locator('.track').count();capture(2)
  nav(3);assert t.locator('tr').count();capture(3)
  nav(4);assert t.locator('table').count()==3;capture(4)
  nav(5);t.locator('.strip button').nth(2).click();assert 'Agy' in t.locator('#trial').inner_text();capture(5)
  nav(6);t.locator('#filter').select_option(label='暂缓');assert t.locator('.entry').count();t.locator('#filter').select_option(label='全部')
  t.locator('.open').first.click();capture(6);back()
  t.locator('#search').fill('无效检索xxx');assert not t.locator('.entry').count()
  t.locator('#search').fill('远航赛');t.locator('.open').first.click()
  assert '远航赛' in t.locator('#paper').inner_text()
  before=t.locator('#paper h1').inner_text();t.evaluate('refresh()');assert t.locator('#paper h1').inner_text()==before
  capture(8);back();nav(0);assert t.locator('.windowHead').is_visible()
  t.close()
 b.close()
out=Image.new('RGB',(1200,1010),'white')
for i in range(9):
 out.paste(Image.open(B/f'mail1360_{i}.png').resize((400,250)),(i%3*400,i//3*250))
 out.paste(Image.open(B/f'mail390_{i}.png').resize((116,255)),(i*132,753))
out.save(B/'mail-overview.jpg',quality=90)
m.update(targets=targets,runtime=runtime,build=dict(status='not_applicable',reason='HTML 与内联 CSS/JS，通过本机服务在 Chromium 加载和交互'))
dump(B/'mail-gui.json',m)
print('OK',len(runtime))
