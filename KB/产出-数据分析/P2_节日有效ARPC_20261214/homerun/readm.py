from pathlib import Path as P
import subprocess,sys,re
s=(P.home()/'.agents/skills/html-deployer/SKILL.md').read_text(encoding='utf8').split('先匿名 GET')[1].split(chr(96)*3)[1].split('\n',1)[1]
url=P('minghao-demo.url').read_text().split('URL=')[1].strip()
def read(rel=''):
 out=P('minghao.snapshot')
 r=subprocess.run([sys.executable,'-I','-X','utf8','-',url,str(out),rel],input=s,encoding='utf8',capture_output=True)
 if r.returncode:print('failed',re.sub('https?://\\S+|[a-zA-Z0-9_-]{30,}','***',r.stderr[-150:]));return ''
 a=out.read_text(encoding='utf8',errors='replace');print('bytes',len(a),re.findall('<title>([^<]+)',a)[:1]);return a
if __name__=='__main__':
 a=read()
 for t in re.findall(r'.{0,50}(?:小额棒球|一棒登月|全垒打|\.mp4|#a[0-9]|iframe src).{0,55}',a)[:14]:print(re.sub('[A-Za-z0-9+/=]{28,}','...',t)[:103])


