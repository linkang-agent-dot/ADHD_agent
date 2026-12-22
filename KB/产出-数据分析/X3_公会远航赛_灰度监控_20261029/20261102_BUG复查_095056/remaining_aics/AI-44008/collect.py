import sys,os,pathlib,datetime as dt,importlib.util,concurrent.futures,json
sys.dont_write_bytecode=True
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent
BASE=R.parents[2]
TZ=dt.timezone(dt.timedelta(hours=8))
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py')
a=mod('adapter',BASE/'上线行为持续监控'/'bug_monitor.py')
v=mod('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py')
import winreg
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def aics():
 path='/ticket-chat/ticket-message-all?ticketId=6ae76dd1f46a0266109d5006'
 rows=a.existing_module().ark(path)
 m.save(R/'aics_latest.json',{'queried_at':dt.datetime.now(TZ).isoformat(),'path':path,'messages':rows})
 print('aics',len(rows),flush=True)
 for x in rows:
  if x.get('sender')=='PLAYER':print('PLAYER',dt.datetime.fromtimestamp(x['createdAt']/1000,TZ).isoformat(),x.get('content'),flush=True)
def warehouse():
 w="partition_date BETWEEN '2026-11-01' AND '2026-11-02' AND user_id='2599280'"
 qs={
 'latest_activity':"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND (activity_type='20' OR json_extract_scalar(attribute1,'$.activityCfgID')='109401') ORDER BY created_at",
 'latest_date_events':"SELECT * FROM v1090.ods_user_event WHERE "+w+" AND event_name='DateDrawCard' ORDER BY created_at",
 'guild_task_rewards':"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND json_extract_scalar(attribute1,'$.unionId')='7670052056451776515' AND json_extract_scalar(attribute1,'$.activityCfgID')='109401' ORDER BY created_at",
 'login_versions':"SELECT created_at_str,server_id,app_version,attribute4,to_hex(sha256(to_utf8(coalesce(open_udid,'')))) open_udid_sha256,to_hex(sha256(to_utf8(coalesce(device_id,'')))) device_id_sha256 FROM v1090.ods_user_login WHERE "+w+" ORDER BY created_at",
 'watermarks':"SELECT 'activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'event',max(created_at_str) FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id='2660'"
 }
 for n,s in qs.items():
  (R/(n+'.sql')).write_text(s,encoding='utf-8');rows=m.query(n,s,R);print(n,len(rows),json.dumps(rows[-2:],ensure_ascii=False),flush=True)
def logs():
 b=dt.datetime.fromisoformat('2026-11-02T02:49:00+08:00');e=dt.datetime.fromisoformat('2026-11-02T02:55:30+08:00')
 qs={
 'guild_accept_window':'{env="prod",type="app/v1",module="PlayService",serverid="2660"} |~ "GuildRegatta|7670052056451776515"',
 'player_accept_all':'{env="prod",type="app/v1",serverid="2660"} |= "2599280"',
 'accept_warnings':'{env="prod",type="app/v1",serverid="2660",level=~"warn|warning|error"}',
 'guild_bi_window':'{env="prod",type="bi/v1",tbName=~"guild_event|user_activity"} |= "7670052056451776515"'
 }
 for n,q in qs.items():rows=v.logs(q,b,e,R/(n+'.json'));print(n,len(rows),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 for f in concurrent.futures.as_completed([p.submit(aics),p.submit(warehouse),p.submit(logs)]):f.result()
