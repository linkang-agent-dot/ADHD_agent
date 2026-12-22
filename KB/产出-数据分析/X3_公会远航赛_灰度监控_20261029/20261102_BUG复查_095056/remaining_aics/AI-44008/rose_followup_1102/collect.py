import pathlib,json,sys,os,datetime as dt,importlib.util,concurrent.futures,winreg
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[3];TZ=dt.timezone(dt.timedelta(hours=8))
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py');a=mod('adapter',BASE/'上线行为持续监控'/'bug_monitor.py');v=mod('verify',BASE/'20261030_正式池故障排查'/'post_hotfix_verify.py')
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def save(n,d):(R/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def aics():
 p='/ticket-chat/ticket-message-all?ticketId=6ae76dd1f46a0266109d5006';rows=a.existing_module().ark(p);save('aics_latest.json',{'queried_at':dt.datetime.now(TZ).isoformat(),'path':p,'messages':rows});print('AICS',len(rows),flush=True)
 for r in rows:
  if r.get('sender')=='PLAYER':print('PLAYER',dt.datetime.fromtimestamp(r['createdAt']/1000,TZ).isoformat(),r.get('content'),flush=True)
def warehouse():
 w="partition_date='2026-11-02' AND server_id='2660' AND user_id='2599280'"
 qs={
 'current_activity':"SELECT created_at_str,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND (activity_type='20' OR json_extract_scalar(attribute1,'$.activityCfgID')='109401') ORDER BY created_at LIMIT 300",
 'date_events':"SELECT created_at_str,event_name,event_paramter FROM v1090.ods_user_event WHERE "+w+" AND event_name='DateDrawCard' ORDER BY created_at LIMIT 300",
 'rose_ticket_assets':"SELECT created_at_str,asset_id,change_type,change_count,balance,reason_id,reason_sub_id,attribute1 FROM v1090.ods_user_asset WHERE "+w+" AND asset_id IN ('Item_1022','Item_140033') ORDER BY created_at LIMIT 300",
 'watermarks':"SELECT 'activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'event',max(created_at_str) FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'asset',max(created_at_str) FROM v1090.ods_user_asset WHERE partition_date='2026-11-02' AND server_id='2660'"
 }
 for n,s in qs.items():
  (R/(n+'.sql')).write_text(s,encoding='utf-8');rows=m.query(n,s,R);print(n,len(rows),json.dumps(rows[-3:],ensure_ascii=False),flush=True)
def logs():
 q='{env="prod",type="app/v1",module="PlayService",serverid="2660"} |= "2599280" |= "GuildRegatta"'
 windows=[('02:55:30','06:00:00'),('06:00:00','09:00:00'),('09:00:00','12:16:00')]
 for i,(b,e) in enumerate(windows):
  rows=v.logs(q,dt.datetime.fromisoformat('2026-11-02T'+b+'+08:00'),dt.datetime.fromisoformat('2026-11-02T'+e+'+08:00'),R/f'player_tasks_{i}.json');print('log',i,len(rows),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:
 for f in concurrent.futures.as_completed([p.submit(aics),p.submit(warehouse),p.submit(logs)]):f.result()
