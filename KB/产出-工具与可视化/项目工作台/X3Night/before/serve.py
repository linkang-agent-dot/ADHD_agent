from board import *
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import unquote,urlsplit
from urllib.request import url2pathname
import mimetypes
PORT=18765
def resources(d):
 return [d.get(k,{}).get('source') for k in ['daily','jan','xmas']]+[r.get('artifact') for r in d.get('win',{}).get('rows',[])]
def mapped(d):
 out=json.loads(json.dumps(d))
 for i,key in enumerate(['daily','jan','xmas']):
  if key in out:out[key]['source']='/source/'+str(i)
 for i,r in enumerate(out.get('win',{}).get('rows',[])):
  if r.get('artifact'):r['artifact']='/source/'+str(i+3)+'/'+hashlib.sha256(r['artifact'].encode()).hexdigest()[:16]
 return out
class Site(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if self.headers.get('Host') not in ('127.0.0.1:18765','localhost:18765'):return self.send_error(403)
  path=urlsplit(self.path).path
  d=obj(B/'cache.json',{});m=mapped(d);j=json.dumps(m,ensure_ascii=False).replace('<',r'\u003c')
  mime='text/html; charset=utf-8';source=False
  if path=='/':body=read(B/'view.htm').replace('/*DATA*/',j).encode()
  elif path=='/data':body=j.encode();mime='application/json; charset=utf-8'
  elif path.startswith('/source/'):
   try:
    i=int(path.split('/')[2]);url=resources(d)[i]
    if not url or path!=resources(m)[i] or not url.startswith('file:///'):raise ValueError
    p=Path(url2pathname(urlsplit(url).path)).resolve(strict=True)
    if p.suffix.lower() not in ['.md','.html','.png','.webp','.jpg','.mp4','.pdf'] or p.stat().st_size>100000000:raise ValueError
    source=True;body=p.read_bytes();mime='text/plain; charset=utf-8' if p.suffix=='.md' else mimetypes.guess_type(p)[0] or 'application/octet-stream'
   except Exception:return self.send_error(404)
  else:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
  self.send_header('Content-Security-Policy',("sandbox allow-scripts; " if source else "")+"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
  self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',PORT),Site).serve_forever()
