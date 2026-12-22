import sys,os,pathlib,importlib.util,winreg,json
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=R.parents[3]
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
s=importlib.util.spec_from_file_location('monitor',BASE/'上线行为持续监控'/'monitor.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
sql="SELECT 'activity' source,max(created_at_str) latest FROM v1090.ods_user_activity WHERE partition_date='2026-11-02' AND server_id='2660' UNION ALL SELECT 'event',max(created_at_str) FROM v1090.ods_user_event WHERE partition_date='2026-11-02' AND server_id='2660'"
(R/'watermarks.sql').write_text(sql,encoding='utf-8');rows=m.query('watermarks',sql,R);print(json.dumps(rows,ensure_ascii=False))
