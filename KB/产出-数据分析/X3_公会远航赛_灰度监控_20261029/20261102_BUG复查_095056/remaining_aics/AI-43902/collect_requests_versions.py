import sys,pathlib,json,datetime as dt,importlib.util,concurrent.futures,hashlib
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8');R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[2];TZ=dt.timezone(dt.timedelta(hours=8))
s=importlib.util.spec_from_file_location('v',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py');v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
sel='{env="prod",type="app/v1",module="PlayService",serverid="2920"}'
def requests(day):
 b=dt.datetime.fromisoformat(day+'T00:00:00+08:00');e=min(dt.datetime.now(TZ),b+dt.timedelta(days=1));q=sel+' |= "ServerPlayer[2863213].ActivityMeta->GuildRegatta"';rows=v.logs(q,b,e,R/('requests_'+day+'.json'));print(day,len(rows),flush=True)
def version():
 b=dt.datetime.fromisoformat('2026-10-31T00:00:00+08:00');e=b+dt.timedelta(days=1);target=R/'client_version_2026-10-31.json';rows=v.logs(sel+' |= "2863213" |~ "(?i)patchVer|DLC|LoginReq|ClientVer|Version"',b,e,target);rec=json.loads(target.read_text(encoding='utf8'));orig=hashlib.sha256(target.read_bytes()).hexdigest();parsed=[]
 for row in rec['rows']:
  if '->LoginReq:' not in row['line']:continue
  pre,raw=row['line'].split('->LoginReq:',1);q=json.loads(raw);ci=q.get('cInfo') or {}
  parsed.append({'at_bjt':row['timestamp'],**{k:ci.get(k) for k in ['version','build','patchVer','tableDataVer','msgVer','scriptVer']},'device_hashes':{k:hashlib.sha256(str(ci.get(k)).encode('utf8')).hexdigest() if ci.get(k) else None for k in ['openUDID','deviceID','androidID','deviceName']}})
  for k in ['accountToken','jwt','characterJwt']:
   if k in q:q[k]='[REDACTED_AUTH_TOKEN]'
  for k in ['deviceToken','flagSecret']:
   if k in ci:ci[k]='[REDACTED]'
  row['line']=pre+'->LoginReq:'+json.dumps(q,ensure_ascii=False,separators=(',',':'))
 rec['redaction']={'fields':['accountToken','jwt','characterJwt','cInfo.deviceToken','cInfo.flagSecret'],'original_sha256':orig};v.save(target,rec);v.save(R/'client_version_summary.json',sorted(parsed,key=lambda x:x['at_bjt']));print('versions',len(parsed),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 fs=[p.submit(requests,d) for d in ['2026-10-29','2026-10-30','2026-10-31','2026-11-01','2026-11-02']]+[p.submit(version)]
 for f in concurrent.futures.as_completed(fs):f.result()
