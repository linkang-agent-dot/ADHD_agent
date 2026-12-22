import http.server,threading,hashlib,json,pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--enable-unsafe-swiftshader'])
 pg=b.new_page(viewport=dict(width=1000,height=740))
 pg.on('pageerror',lambda e:errors.append(str(e)[:120]))
 pg.goto('http://127.0.0.1:%d/Marina.html'%srv.server_port)
 def shot(n,delay=380):
  pg.wait_for_function('()=>!!data[k].tex && !gl.isContextLost()',timeout=8000);pg.wait_for_timeout(delay);print(n,pg.locator('#num').inner_text(),errors,flush=True);pg.screenshot(path=n+'.png',timeout=15000)
 def click(id):pg.locator('#'+id).click(timeout=4000)
 shot('full',1000);click('face');shot('portrait');click('action');shot('wave',1460)
 click('back');shot('back')
 click('gray');shot('clay');click('gray')
 pg.locator('#choose button').nth(1).click();shot('bcheck',550);click('action');shot('bturn',630)
 pg.locator('#choose button').nth(0).click();shot('acheck')
 pg.set_viewport_size(dict(width=390,height=844));pg.locator('#choose button').nth(2).click();shot('phone');click('face');shot('phoneface')
 b.close()
srv.shutdown()
canvas=Image.new('RGB',(1200,1140),'#0c1724')
for i,n in enumerate('full portrait wave back clay bcheck bturn acheck phone phoneface'.split()):
 im=Image.open(n+'.png');im.thumbnail((395,292) if i<8 else (200,286));canvas.paste(im,((i%3)*400,i//3*294) if i<8 else (800+(i-8)*186,588))
canvas.crop((0,0,1200,880)).save('review.jpg',quality=94)
assert not errors

