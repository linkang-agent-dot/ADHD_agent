from board import *
from playwright.sync_api import sync_playwright
from PIL import Image
m=obj(B/'simple-gui.json')
targets={str(B/'view.htm'):hashlib.sha256((B/'view.htm').read_bytes()).hexdigest()}
runtime=[]
with sync_playwright() as pl:
 b=pl.chromium.launch();t=b.new_page();t.set_default_timeout(2500)
 errors=[];t.on('pageerror',lambda e:errors.append(str(e)[:140]))
 t.goto('http://127.0.0.1:18765/');print(errors)
 for width in (1350,390):
  t.set_viewport_size(dict(width=width,height=900))
  for i,v in enumerate(m['views']):
   if i==0:
    t.locator('#tools button').click()
    assert t.locator('.milestone').count()
    t.locator('#search').fill('无匹配窗口测试');assert t.locator('.empty').count()
    t.locator('#search').fill('')
   if i==1:
    t.locator('#kind').select_option(label='需关注');t.locator('#kind').select_option(label='全部');t.locator('.task').first.click();assert t.locator('.focus').count()
   if i==2:
    t.get_by_text('完整排期 ↗',exact=True).click();t.locator('.strip button').last.click();assert t.locator('.track').count()
   if i==3:t.locator('#more').select_option('3');assert t.locator('tr').count()
   if i==4:
    t.locator('#review summary').click();assert t.locator('#review table').first.is_visible();t.locator('#review').evaluate('e=>e.scrollIntoView()')
   if i==5:
    t.locator('#more').select_option('5');t.locator('.strip button').nth(2).click();assert 'Agy' in t.locator('#trial').inner_text()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,v)
   assert not errors,errors
   shot=B/f'simple{width}_{i}.png';t.screenshot(path=str(shot))
   if width==1350:runtime.append(dict(view=v,screenshot=str(shot),checks=dict(bounds=True,text=True,resources=True,interaction_states=True),tested_targets=targets))
   if i==1:t.locator('.focus').click();assert not t.locator('.focus').count()
   if i in [2,3,5]:t.get_by_text('返回看板').click()
   if i==4:t.locator('#review summary').click()
 b.close()
out=Image.new('RGB',(1200,850),'white')
for i in range(6):
 out.paste(Image.open(B/f'simple1350_{i}.png').resize((400,265)),(i%3*400,i//3*265))
 out.paste(Image.open(B/f'simple390_{i}.png').resize((138,318)),(i*200,530))
out.save(B/'simple-review.jpg',quality=90)
m.update(targets=targets,runtime=runtime,build=dict(status='not_applicable',reason='仅 HTML 模板与内联 JS，由本机 Chromium 实际加载运行'))
dump(B/'simple-gui.json',m)
print('OK',len(runtime))
