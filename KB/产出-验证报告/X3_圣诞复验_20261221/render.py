from pathlib import Path
from playwright.sync_api import sync_playwright
import threading,http.server
class Page(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header("Content-type","text/html; charset=utf-8");self.end_headers()
  self.wfile.write(Path("圣诞Unity复验.html").read_bytes())
srv=http.server.HTTPServer(('127.0.0.1',0),Page)
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as q:
 b=q.chromium.launch(headless=True)
 p=b.new_page(viewport={'width':1050,'height':870},device_scale_factor=0.6)
 p.goto('http://127.0.0.1:'+str(srv.server_port)+'/')
 print(p.title(),p.evaluate('Array.from(document.images).filter(x=>x.naturalWidth>0).length'))
 p.screenshot(path='report-preview.png')
 b.close()
srv.shutdown()
