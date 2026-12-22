import pathlib,json,sys,os,datetime as dt,importlib.util,concurrent.futures,winreg
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029')
def mod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=mod('monitor',BASE/'上线行为持续监控/monitor.py');a=mod('adapter',BASE/'上线行为持续监控/bug_monitor.py')
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
def query(n,s):
 (R/(n+'.sql')).write_text(s,encoding='utf-8');rows=m.query(n,s,R);print(n,len(rows),'keys',list(rows[0]) if rows else [],flush=True);return rows
def warehouse():
 w="partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id IN ('2167197','2625964')"
 query('orders_raw',"SELECT * FROM v1090.ods_user_order WHERE "+w+" ORDER BY created_at LIMIT 200")
 query('activity_raw',"SELECT created_at_str,server_id,user_id,activity_id,activity_type,attribute1 FROM v1090.ods_user_activity WHERE "+w+" AND (activity_id='102290' OR json_extract_scalar(attribute1,'$.activityCfgID')='102290') ORDER BY created_at LIMIT 500")
 query('gift_event_names',"SELECT user_id,event_name,count(*) n,min(created_at_str) first_at,max(created_at_str) last_at FROM v1090.ods_user_event WHERE "+w+" AND regexp_like(lower(event_name),'gift|pay|activity|pack|battlepass|timecycle') GROUP BY user_id,event_name ORDER BY user_id,event_name LIMIT 100")
def basic():
 for uid,srv in [('2167197','2370'),('2625964','2690')]:
  path=f'/game_info/{uid}/basic?serverId={srv}';data=a.existing_module().ark(path);m.save(R/f'basic_{uid}.json',{'queried_at':dt.datetime.now().astimezone().isoformat(),'path':path,'data':data});print('basic',uid,type(data).__name__,list(data) if isinstance(data,dict) else len(data),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:
 for f in concurrent.futures.as_completed([p.submit(warehouse),p.submit(basic)]):f.result()
