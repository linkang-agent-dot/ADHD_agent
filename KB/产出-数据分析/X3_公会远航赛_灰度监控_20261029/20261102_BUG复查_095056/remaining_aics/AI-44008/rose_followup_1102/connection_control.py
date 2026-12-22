import pathlib,json,subprocess,datetime as dt
R=pathlib.Path(__file__).resolve().parent
base='{env="prod",type="app/v1",module="PlayService",serverid="2660",host="x3-prod-gs-033-sv-x3a3"}'
def query(name,b,e,q):
 args=['logcli','query','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--from='+b,'--to='+e,'--limit=1000','--quiet','--output=jsonl','--include-common-labels',q]
 d={'from_utc':b,'to_utc':e,'query':q,'queried_at':dt.datetime.now().astimezone().isoformat(),'limit':1000,'labels_source':'../player_accept_all.json，2026-11-02T02:50:57.961 TaskOpReq实际labels'}
 try:
  p=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=60);rows=[json.loads(x) for x in p.stdout.splitlines() if x.strip()];d.update(returncode=p.returncode,rows=rows,saturated=len(rows)>=1000,stderr=p.stderr)
 except subprocess.TimeoutExpired:d.update(status='timeout_60s',rows=None,absence_not_proven=True)
 (R/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(name,d.get('status','completed'),None if d['rows'] is None else len(d['rows']),flush=True);return d
control=query('connection_control','2026-11-01T18:50:00Z','2026-11-01T18:51:00Z',base+' |= "2599280"')
if control.get('returncode')==0 and control.get('rows'):
 query('task_response_exact','2026-11-01T18:50:00Z','2026-11-01T18:53:00Z',base+' |= "SendToClient[2599280]"')
