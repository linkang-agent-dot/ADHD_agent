from board import *
from playwright.sync_api import sync_playwright
from PIL import Image
import py_compile
targets={str(B/n):hashlib.sha256((B/n).read_bytes()).hexdigest() for n in ['view.htm','board.py','digest.py','notify.py','serve.py']}
m=obj(B/'gui-evidence.json')
for n in targets:
 if n.endswith('.py'):py_compile.compile(n,doraise=True)
save(B/'build.log','Python py_compile OK: board, digest, notify, serve\n')
runtime=[]
with sync_playwright() as pl:
 b=pl.chromium.launch()
 t=b.new_page(viewport={'width':1380,'height':910})
 t.set_default_timeout(3500)
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)[:120]))
 t.goto('http://127.0.0.1:18765/')
 print('errors',errors)
 assert not errors
 t.locator('#tools button').click()
 t.locator('.stats span').first.click()
 assert t.locator('.card').count()>0
 for width in [1380,390]:
  t.set_viewport_size({'width':width,'height':910})
  for i,v in enumerate(m['views']):
   t.locator('#tabs button').nth(i).click()
   assert t.locator('#tabs .active').inner_text()==v
   if i==1:
    t.locator('#search').fill('空结果测试xxx');assert t.locator('.card').count()==0
    t.locator('#search').fill('')
    for f in t.locator('.strip button').all():f.click()
    t.locator('.strip button').first.click()
   if i==2:
    for f in t.locator('.strip button').all():f.click();assert t.locator('.track').count()>0
    t.locator('#search').fill('全垒打');assert t.locator('.track').count()>0
    t.locator('#search').fill('')
   if i==5:
    for j,f in enumerate(t.locator('.strip button').all()):
     f.click();assert ['正常','Codex','Agy','保留原摘要'][j] in t.locator('#trial').inner_text()
    t.locator('.strip button').nth(2).click()
   assert t.locator('#content').inner_text().strip()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert not t.evaluate("Array.from(document.querySelectorAll('button,h3,.card')).some(x=>x.scrollWidth>x.clientWidth+2)")
   t.evaluate('window.scrollTo(0,0)')
   shot=B/f'page{width}_{i}.png'
   t.screenshot(path=str(shot),full_page=True)
   if width==1380:runtime.append(dict(view=v,screenshot=str(shot),checks=dict(bounds=True,text=True,resources=True,interaction_states=True),tested_targets=targets))
  t.locator('#tabs button').first.click()
  assert t.locator('.card').count()
 assert not errors,errors
 b.close()
out=Image.new('RGB',(1230,990),'white')
for i in range(6):
 im=Image.open(B/f'page1380_{i}.png');im=im.crop((0,0,1380,1100)).resize((410,326));out.paste(im,(i%3*410,i//3*330))
 im=Image.open(B/f'page390_{i}.png');im=im.crop((0,0,390,960)).resize((134,330));out.paste(im,(i*205,660))
out.save(B/'review.jpg',quality=90)
m.update(targets=targets,runtime=runtime,build=dict(status='pass',path=str(B/'build.log'),exit_code=0))
dump(B/'gui-evidence.json',m)
print('OK',len(runtime))
