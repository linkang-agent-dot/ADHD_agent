# 本地预览用：支持 Range 请求的静态服务器（视频定位需要）。用法: rangesrv.py <目录> <端口>
import os,sys,re,http.server,socketserver
root,port=sys.argv[1],int(sys.argv[2]);os.chdir(root)
class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        rg=self.headers.get('Range');path=self.translate_path(self.path)
        if not rg or not os.path.isfile(path):return super().send_head()
        m=re.match(r'bytes=(\d*)-(\d*)',rg);size=os.path.getsize(path)
        a=int(m.group(1)) if m.group(1) else 0;b=int(m.group(2)) if m.group(2) else size-1;b=min(b,size-1)
        f=open(path,'rb');f.seek(a);self.send_response(206);self.send_header('Content-Type',self.guess_type(path))
        self.send_header('Accept-Ranges','bytes');self.send_header('Content-Range',f'bytes {a}-{b}/{size}');self.send_header('Content-Length',str(b-a+1));self.end_headers()
        self._left=b-a+1;return f
    def copyfile(self,src,dst):
        n=getattr(self,'_left',None)
        if n is None:return super().copyfile(src,dst)
        while n>0:
            d=src.read(min(65536,n))
            if not d:break
            dst.write(d);n-=len(d)
    def log_message(self,*a):pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer):
    daemon_threads=True
    request_queue_size=256
S(('',port),H).serve_forever()
