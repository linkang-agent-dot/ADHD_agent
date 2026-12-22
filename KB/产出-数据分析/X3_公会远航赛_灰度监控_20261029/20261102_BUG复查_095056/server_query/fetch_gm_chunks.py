import pathlib,requests,re,concurrent.futures,sys
sys.stdout.reconfigure(encoding='utf-8');requests.packages.urllib3.disable_warnings();R=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\server_query\frontend');rt=(R/'runtime.6e3b036e.js').read_text(encoding='utf8')
urls=[]
for chunk in [6287,9016,2076]:
 h=re.search(r'\b'+str(chunk)+r':"([a-f0-9]{8})"',rt)[1];name='common' if chunk==2076 else str(chunk);urls.append('https://igame.tap4fun.com/static/js/'+name+'.'+h+'.js')
def fetch(u):
 r=requests.get(u,timeout=60,verify=False);r.raise_for_status();p=R/u.rsplit('/',1)[1];p.write_bytes(r.content);return p
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:files=list(p.map(fetch,urls))
for f in files:
 s=f.read_text(encoding='utf8');s=re.sub(r'\\u([a-fA-F0-9]{4})',lambda m:chr(int(m[1],16)),s);print(f.name,f.stat().st_size)
 for term in ['服务器查询','服务器','query','查询','funcName','operateType','feval','Telnet','GM']:
  hits=[m.start() for m in re.finditer(re.escape(term),s,re.I)]
  if hits:
   print(term,len(hits))
   for pos in hits[:3]:print(s[max(0,pos-130):pos+300])
