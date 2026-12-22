from board import *
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import unquote,urlsplit
from urllib.request import url2pathname
import mimetypes
PORT=18765
import flow
def slots(d):
 """可从页面打开的本机文件，顺序即 /source/ 编号。"""
 return [(d.get(k,{}),'source') for k in ['daily','jan','xmas']]+[(r,'artifact') for r in d.get('win',{}).get('rows',[])]+[(d.get('night',{}),'source')]+[(t,'artifact') for c in d.get('flow',{}).get('cases',[]) for t in c['tasks']]+[(m,'src') for c in d.get('flow',{}).get('cases',[]) for t in c['tasks'] for m in t.get('shots',[])]
def resources(d):return [o.get(k) for o,k in slots(d)]
def mapped(d):
 out=json.loads(json.dumps(d))
 for i,(o,k) in enumerate(slots(out)):
  if o.get(k):o[k]='/source/'+str(i)+('' if i<3 else '/'+hashlib.sha256(o[k].encode()).hexdigest()[:16])
 return out
def cached():
 d=obj(B/'cache.json',{})
 try:d['flow']=flow.show()
 except Exception as e:d.setdefault('errors',[]).append('管线 '+type(e).__name__)
 return d
class Site(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if self.headers.get('Host') not in ('127.0.0.1:18765','localhost:18765'):return self.send_error(403)
  path=urlsplit(self.path).path
  d=cached();m=mapped(d);j=json.dumps(m,ensure_ascii=False).replace('<',r'\u003c')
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
  self.send_header('Content-Security-Policy',("sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; frame-ancestors 'self'; base-uri 'none'" if source else "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' data:; media-src 'self'; frame-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"))
  self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_POST(self):
  # 只接受本页发来的管线操作：自定义请求头让跨站表单与简单请求过不来
  if self.headers.get('Host') not in ('127.0.0.1:18765','localhost:18765') or self.headers.get('X-Flow')!='1' or urlsplit(self.path).path!='/flow':return self.send_error(403)
  try:
   a=json.loads(self.rfile.read(min(int(self.headers.get('Content-Length',0)),20000)))
   if a['op']=='new':flow.new(a['title'],a.get('track','full'),a.get('brief',''),draft=bool(a.get('draft')))
   elif a['op']=='caseauto':flow.case_auto(a.get('id'),bool(a.get('on')))
   elif a['op']=='say':
    w=next((r for r in cached().get('win',{}).get('rows',[]) if r.get('name')==a.get('win')),None)
    if not w:raise ValueError('没有这个窗口')
    res=flow.say(w['name'],a.get('text',''),w.get('kind','claude'),w.get('sid',''),w.get('state')=='running')
    if res.startswith('失败'):raise ValueError(res)
   elif a['op']=='mark':flow.mark(a.get('id'),a.get('note',''))
   elif a['op']=='link':flow.human('link',a.get('id'),a.get('win',''))
   elif a['op'] in ('start','drop','set'):flow.case_op(a['op'],a.get('id'),a.get('track',''),a.get('start',''))
   elif a['op'] in ('approve','back','reply','retry','skip','cancel','auto'):flow.human(a['op'],a.get('id'),a.get('note',''),a.get('to',''),a.get('fix'))
   else:raise ValueError
   if a['op'] not in ('auto','say'):flow.tick()
   body=json.dumps(mapped(cached()),ensure_ascii=False).encode();code=200
  except Exception as e:body=json.dumps(dict(error=str(e)[:200]),ensure_ascii=False).encode();code=400
  self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',PORT),Site).serve_forever()
