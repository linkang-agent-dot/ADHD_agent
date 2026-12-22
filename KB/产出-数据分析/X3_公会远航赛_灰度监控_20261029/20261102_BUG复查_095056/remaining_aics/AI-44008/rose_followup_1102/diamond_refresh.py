import pathlib,json,sys,os,datetime as dt,importlib.util,concurrent.futures,winreg
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent/'diamond_refresh';R.mkdir(exist_ok=True);BASE=R.parents[4]
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控'/'monitor.py');a=mod('adapter',BASE/'上线行为持续监控'/'bug_monitor.py')
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def aics():
 rows=a.existing_module().ark('/ticket-chat/ticket-message-all?ticketId=6ae748e8f46a0266109d208e');(R/'aics.json').write_text(json.dumps({'queried_at':dt.datetime.now().astimezone().isoformat(),'messages':rows},ensure_ascii=False,indent=2),encoding='utf-8');print('AICS diamond',len(rows),flush=True)
def warehouse():
 w="partition_date='2026-11-02' AND server_id='2280' AND user_id='2086290'"
 qs={
 'assets_incremental':"SELECT created_at_str,asset_id,change_type,change_count,balance,reason_id,reason_sub_id FROM v1090.ods_user_asset WHERE "+w+" AND created_at_str>='2026-11-02 10:55:00' AND asset_id='Item_1002' ORDER BY created_at LIMIT 300",
 'task_activity':"SELECT created_at_str,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND (activity_type='20' OR json_extract_scalar(attribute1,'$.activityCfgID')='109401') ORDER BY created_at LIMIT 300",
 'event_summary':"SELECT event_name,count(*) n,max(created_at_str) latest FROM v1090.ods_user_event WHERE "+w+" AND created_at_str>='2026-11-02 10:55:00' GROUP BY event_name ORDER BY latest DESC LIMIT 40",
 'watermarks':"SELECT 'asset_server' source,max(created_at_str) latest FROM v1090.ods_user_asset WHERE partition_date='2026-11-02' AND server_id='2280' UNION ALL SELECT 'activity_server',max(created_at_str) FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2280' UNION ALL SELECT 'event_server',max(created_at_str) FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id='2280' UNION ALL SELECT 'asset_player',max(created_at_str) FROM v1090.ods_user_asset WHERE "+w+" UNION ALL SELECT 'activity_player',max(created_at_str) FROM v1090.ods_user_activity WHERE "+w
 }
 for n,s in qs.items():
  (R/(n+'.sql')).write_text(s,encoding='utf-8');rows=m.query(n,s,R);print(n,len(rows),json.dumps(rows[-3:],ensure_ascii=False),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for f in concurrent.futures.as_completed([p.submit(aics),p.submit(warehouse)]):f.result()
