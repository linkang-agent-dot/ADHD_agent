import pathlib,json,datetime as dt,subprocess,concurrent.futures,sys
sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(__file__).resolve().parent
q='{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280" |= "GuildRegatta"'
def run(name,b,e):
 args=['logcli','query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from='+dt.datetime.fromisoformat(b).astimezone(dt.timezone.utc).isoformat(),'--to='+dt.datetime.fromisoformat(e).astimezone(dt.timezone.utc).isoformat(),'--limit=1000','--quiet','--output=jsonl','--include-common-labels',q]
 out={'query':q,'from':b,'to':e,'queried_at':dt.datetime.now().astimezone().isoformat(),'limit':1000}
 try:
  p=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=65)
  rows=[json.loads(x) for x in p.stdout.splitlines() if x.strip()];out.update(returncode=p.returncode,rows=rows,saturated=len(rows)>=1000,stderr=p.stderr)
 except subprocess.TimeoutExpired:out.update(status='timeout_65s',rows=None,absence_not_proven=True)
 (R/(name+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(name,out.get('status',out.get('returncode')),None if out['rows'] is None else len(out['rows']),flush=True)
(R/'long_log_attempt.json').write_text(json.dumps({'from':'2026-11-02T02:55:30+08:00','to':'2026-11-02T06:00:00+08:00','query':q,'status':'timeout_180s','rows':None,'remaining_windows':'未执行06-09和09-12:16；不能当作无请求'},ensure_ascii=False,indent=2),encoding='utf-8')
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for f in concurrent.futures.as_completed([p.submit(run,'near_complaint','2026-11-02T02:55:30+08:00','2026-11-02T03:10:00+08:00'),p.submit(run,'latest_requests','2026-11-02T11:45:00+08:00','2026-11-02T12:16:00+08:00')]):f.result()
