"""Read-only preview origin: serves exactly one approved HTML file, never a directory."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from datetime import datetime,timezone
import argparse,gzip,hashlib,json,os,threading

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--html',required=True);parser.add_argument('--state',required=True)
parser.add_argument('--port',type=int,default=0)
args=parser.parse_args()
source=Path(args.html).resolve();html=source.read_bytes();compressed=gzip.compress(html,compresslevel=6)
version=source.stat().st_mtime_ns;cache_lock=threading.Lock()
def payload():
    global html,compressed,version
    with cache_lock:
        current=source.stat().st_mtime_ns
        if current!=version:
            html=source.read_bytes();compressed=gzip.compress(html,compresslevel=6);version=current
        return html,compressed

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    server_version='SurveyPreview'
    sys_version=''
    def log_message(self,*args):pass
    def deliver(self,head=False):
        path=urlsplit(self.path).path
        html,compressed=payload()
        if path=='/ready.txt':
            body=('Tavern Legend survey preview ready.\nHTML SHA256: '+hashlib.sha256(html).hexdigest()+'\n').encode('utf-8')
            self.send_response(200);self.send_header('Content-Type','text/plain; charset=utf-8');self.send_header('Cache-Control','no-store')
        elif path not in ['/', '/index.html']:
            body=b'Not found';self.send_response(404);self.send_header('Content-Type','text/plain; charset=utf-8')
        else:
            zipped='gzip' in self.headers.get('Accept-Encoding','')
            body=compressed if zipped else html
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
            if zipped:self.send_header('Content-Encoding','gzip')
            self.send_header('Vary','Accept-Encoding')
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','strict-origin-when-cross-origin')
        self.send_header('Content-Length',str(len(body)));self.end_headers()
        if not head:self.wfile.write(body)
    def do_GET(self):self.deliver()
    def do_HEAD(self):self.deliver(head=True)
    def do_POST(self):
        self.send_response(405);self.send_header('Allow','GET, HEAD');self.send_header('Content-Length','0');self.send_header('Connection','close');self.end_headers();self.close_connection=True

server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
state={'pid':os.getpid(),'bind':'127.0.0.1','port':server.server_address[1],'started_at':datetime.now(timezone.utc).isoformat(),'html_sha256':hashlib.sha256(html).hexdigest(),'served_paths':['/','/index.html','/ready.txt'],'data_submission':'Direct to existing Google Forms; this server accepts no POST'}
path=Path(args.state);temp=path.with_suffix('.tmp');temp.write_text(json.dumps(state,indent=2),encoding='utf-8');temp.replace(path)
server.serve_forever()
