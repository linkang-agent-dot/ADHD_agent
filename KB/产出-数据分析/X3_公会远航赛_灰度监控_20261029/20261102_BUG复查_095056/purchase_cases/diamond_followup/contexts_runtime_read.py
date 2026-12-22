import sys,os,pathlib,json,datetime as dt,importlib.util,concurrent.futures,urllib.parse
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
ROOT=pathlib.Path(__file__).resolve().parent;BASE=ROOT.parents[2];TZ=dt.timezone(dt.timedelta(hours=8))
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
v=mod('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py');m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py')
def log_job(n,b,e,q):
 r=v.logs(q,dt.datetime.fromisoformat(b),dt.datetime.fromisoformat(e),ROOT/(n+'.json'));print(n,len(r),flush=True)
sel='{env="prod",type="app/v1",module="PlayService",serverid="2280"}'
jobs=[('first_accept_context','2026-10-30T16:50:15+08:00','2026-10-30T16:51:40+08:00',sel+' |= "2086290"'),('first_accept_errors','2026-10-30T16:50:15+08:00','2026-10-30T16:51:40+08:00','{env="prod",type="app/v1",module="PlayService",serverid="2280",level=~"error|warn|warning"}'),('first_accept_acks','2026-10-30T16:50:15+08:00','2026-10-30T16:51:40+08:00',sel+' |~ "GuildRegattaTaskOpAck|1017266|GuildRegatta.*(error|exception|failed)"')]
for day in ['2026-10-30','2026-10-31','2026-11-01']:
 b=dt.datetime.fromisoformat(day+'T00:00:00+08:00');e=b+dt.timedelta(days=1)
 jobs.append(('client_version_'+day,b.isoformat(),e.isoformat(),sel+' |= "2086290" |~ "(?i)patchVer|DLC|LoginReq|ClientVer|Version"'))
def igame():
 a=json.loads((pathlib.Path.home()/'.igame-auth.json').read_text(encoding='utf8'));adapter=mod('bug_adapter',BASE/'上线行为持续监控'/'bug_monitor.py');old=adapter.existing_module()
 assert str(a.get('gameId','1090'))=='1090'
 h={'accept':'*/*','authorization':'Bearer '+a['token'],'clientid':a.get('clientId'),'gameid':'1090','regionid':a.get('regionId','201'),'origin':'https://igame.tap4fun.com','referer':'https://igame.tap4fun.com/'}
 for label,path in [('basic','/game_info/2086290/basic'),('custom','/game_info/2086290/custom')]:
  r=old.requests.get(old.ARK+path,params={'serverId':'2280'},headers=h,verify=False,timeout=60)
  try:data=r.json()
  except Exception:data={'non_json':r.text[:2000]}
  m.save(ROOT/('igame_'+label+'.json'),{'queried_at':dt.datetime.now(TZ).isoformat(),'path':path,'query':{'serverId':'2280'},'http_status':r.status_code,'response':data});print('igame',label,r.status_code,'success',data.get('success'),'keys',list((data.get('data') or {}).keys()) if isinstance(data.get('data'),dict) else str(type(data.get('data'))),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 fs=[p.submit(log_job,*j) for j in jobs]+[p.submit(igame)]
 for f in concurrent.futures.as_completed(fs):f.result()
