import pathlib,requests,re,json,concurrent.futures,sys
sys.stdout.reconfigure(encoding='utf-8');requests.packages.urllib3.disable_warnings();R=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\server_query\frontend');scripts=json.loads((R/'script_index.json').read_text(encoding='utf8'))['scripts']
def get(url):
 q=requests.get(url,timeout=60,verify=False);q.raise_for_status();p=R/url.rsplit('/',1)[1];p.write_bytes(q.content);return p
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:files=list(p.map(get,scripts))
terms=['服务器查询','serverQuery','queryServer','query-operate','feval','entity','telnet','queryserver']
for f in files:
 s=f.read_text(encoding='utf8');print(f.name,'bytes',f.stat().st_size)
 for term in terms:
  hits=[m.start() for m in re.finditer(re.escape(term),s,re.I)]
  if hits:
   print(term,'hits',len(hits))
   for pos in hits[:5]:print(s[max(0,pos-170):pos+350])
