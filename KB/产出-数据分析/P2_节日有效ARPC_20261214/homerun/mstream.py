from readm import *
import requests,os
assert url.startswith('https://demo.tap4fun.com/P2%') and url.endswith('_6b2ec643/#a0')
token=os.getenv('DEMO_TOKEN') or (P.home()/'.demo-token').read_text().strip()
with requests.get(url,headers={'Authorization':'Bearer '+token,'Sec-Fetch-Mode':'cors'},stream=True,allow_redirects=False,timeout=45) as r:
 print(r.status_code,r.headers.get('Content-Length'),flush=True)
 if r.status_code!=200:exit()
 f=P('minghao.snapshot')
 with f.open('wb') as o:
  for part in r.iter_content(1024*1024):o.write(part)
a=f.read_text(encoding='utf8',errors='ignore')
print(len(a),re.findall('<title>([^<]+)',a)[:1])
for t in re.finditer(r'棒球|一棒登月|全垒打|\.mp4|#a[0-9]|iframe src',a):
 print(re.sub('[A-Za-z0-9+/=]{24,}','...',a[t.start()-40:t.end()+60])[:105]); 
 if t.start()>500000:break
