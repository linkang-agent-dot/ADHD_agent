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
 pg.on('console',lambda msg: print(msg.text[:550],flush=True) if msg.type=="error" else None)
 pg.on('pageerror',lambda e:print(str(e)[:260],flush=True))
 pg.goto('http://127.0.0.1:%d/Summer.html'%srv.server_port)
 pg.wait_for_function("window.ready",timeout=20000)
 def take(n,ms):
  pg.wait_for_timeout(ms);pg.screenshot(path='summer'+n+'.jpg',quality=94);print(n,errors,flush=True)
 take('1',1450);pg.evaluate('window.freeze=1.3;near.click()');take('2',1400)
 pg.evaluate('window.freeze=1.2;toss.click()');take('3',940)
 pg.set_viewport_size(dict(width=390,height=844));pg.evaluate("document.querySelector('#view').click()");take('4',1450)
 b.close()
srv.shutdown()

