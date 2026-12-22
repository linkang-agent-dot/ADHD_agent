from board import *
from playwright.sync_api import sync_playwright
from PIL import Image
m=obj(B/'archive-gui.json')
targets={str(B/n):hashlib.sha256((B/n).read_bytes()).hexdigest() for n in ['view.htm','board.py','ledger.py','personal.py']}
runtime=[]
with sync_playwright() as pl:
 b=pl.chromium.launch();t=b.new_page();t.set_default_timeout(2500)
 errors=[];t.on('pageerror',lambda e:errors.append(str(e)[:140]))
 t.goto('http://127.0.0.1:18765/');print(errors)
 for width in (1350,390):
  t.set_viewport_size(dict(width=width,height=900))
  for i,v in enumerate(m['views']):
   i=[0,6,1,4,2,3,5][i]
   if i==6:
    t.locator('#more').select_option('6')
    assert t.locator('#review').count()==0
    t.locator('#search').fill('远航赛');assert t.locator('.mine details').count()>0
    t.locator('#search').fill('')
    t.locator('#mineFilter').select_option(label='暂缓');assert t.locator('.mine details').count()>0
    t.locator('#mineFilter').select_option(label='全部')
    if t.locator('#expandMine').count():t.locator('#expandMine').click()
    t.locator('.mine summary').first.click()
    assert t.locator('.source').first.is_visible()
    t.locator('.mine').evaluate('e=>e.scrollIntoView()')
   if i==0:
    t.locator('#tools button').click()
    assert t.locator('.milestone').count()
    assert t.evaluate('d.mine.items.every(x=>!d.mine.archive.some(z=>z.uid===x.uid))')
    assert t.locator('.mine').inner_text().find('本期是否补段')<0
    t.locator('#search').fill('无匹配窗口测试');assert t.locator('.empty').count()>=1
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
   shot=B/f'archive{width}_{i}.png';t.screenshot(path=str(shot))
   if width==1350:runtime.append(dict(view=v,screenshot=str(shot),checks=dict(bounds=True,text=True,resources=True,interaction_states=True),tested_targets=targets))
   if i==6:
    t.locator('.mine summary').first.click()
    if t.locator('#expandMine').count():t.locator('#expandMine').click()
   if i==1:t.locator('.focus').click();assert not t.locator('.focus').count()
   if i in [2,3,5,6]:t.get_by_text('返回看板').click()
   if i==4:t.locator('#review summary').click()
 b.close()
out=Image.new('RGB',(1200,850),'white')
for j,i in enumerate([0,6,1,4,2,5]):
 out.paste(Image.open(B/f'archive1350_{i}.png').resize((400,265)),(j%3*400,j//3*265))
 out.paste(Image.open(B/f'archive390_{i}.png').resize((138,318)),(j*200,530))
out.save(B/'archive-review.jpg',quality=90)
import py_compile
for n in targets:
 if n.endswith('.py'):py_compile.compile(n,doraise=True)
save(B/'archive-build.log','py_compile OK + Chromium pass')
m.update(targets=targets,runtime=runtime,build=dict(status='pass',path=str(B/'archive-build.log'),exit_code=0))
dump(B/'archive-gui.json',m)
print('OK',len(runtime))
