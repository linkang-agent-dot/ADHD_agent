import sys,os,pathlib,json,datetime as dt,importlib.util,concurrent.futures
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
ROOT=pathlib.Path(__file__).resolve().parent;BASE=ROOT.parents[2];TZ=dt.timezone(dt.timedelta(hours=8))
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
v=mod('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py')
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
now=dt.datetime.now(TZ)
def logs(day):
 b=dt.datetime.fromisoformat(day+'T00:00:00+08:00');e=min(now,b+dt.timedelta(days=1))
 q='{env="prod",type="app/v1",module="PlayService",serverid="2280"} |= "ServerPlayer[2086290].ActivityMeta->GuildRegatta"'
 rows=v.logs(q,b,e,ROOT/('requests_'+day+'.json'));print('requests',day,len(rows),flush=True)
def warehouse():
 w="partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id='2086290'"
 qs={'latest_activity':"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND (activity_type='20' OR json_extract_scalar(attribute1,'$.activityCfgID')='109401') ORDER BY created_at",'latest_watermarks':"SELECT 'user_activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE "+w+" UNION ALL SELECT 'user_asset',max(created_at_str) FROM v1090.ods_user_asset WHERE "+w+" UNION ALL SELECT 'server_activity',max(created_at_str) FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2280'"}
 for n,s in qs.items():r=m.query(n,s,ROOT);print(n,len(r),json.dumps(r[-4:],ensure_ascii=False),flush=True)
def contexts():
 b=dt.datetime.fromisoformat('2026-11-01T22:09:25+08:00');e=dt.datetime.fromisoformat('2026-11-01T22:10:15+08:00')
 qs={'purchase_context':'{env="prod",type="app/v1",module="PlayService",serverid="2280"} |= "2086290"','purchase_errors':'{env="prod",type="app/v1",module="PlayService",serverid="2280",level=~"error|warn|warning"}','purchase_acks':'{env="prod",type="app/v1",module="PlayService",serverid="2280"} |~ "GuildRegattaTaskOpAck|GuildRegattaTaskRewardAck|1017266|GuildRegatta.*(error|exception|failed)"'}
 for n,q in qs.items():r=v.logs(q,b,e,ROOT/(n+'.json'));print(n,len(r),flush=True)
def aics():
 adapter=mod('bug_adapter',BASE/'上线行为持续监控'/'bug_monitor.py');old=adapter.existing_module()
 path='/ticket-chat/ticket-message-all?ticketId=6ae748e8f46a0266109d208e'
 rows=old.ark(path);m.save(ROOT/'latest_aics_messages.json',{'queried_at':now.isoformat(),'path':path,'messages':rows});print('aics',len(rows),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 jobs=[p.submit(logs,d) for d in ['2026-10-29','2026-10-30','2026-10-31','2026-11-02']]+[p.submit(warehouse),p.submit(contexts),p.submit(aics)]
 for j in concurrent.futures.as_completed(jobs):j.result()
