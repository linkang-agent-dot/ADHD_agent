import pathlib,json,sys,os,importlib.util,winreg
sys.dont_write_bytecode=True;sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).resolve().parent;BASE=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029')
s=importlib.util.spec_from_file_location('monitor',BASE/'上线行为持续监控/monitor.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
sql="SELECT created_at_str,server_id,user_id,activity_id,activity_type,activity_start_time,activity_end_time,attribute1 FROM v1090.ods_user_activity WHERE partition_date BETWEEN '2026-10-29' AND '2026-11-02' AND user_id IN ('2167197','2625964') AND (activity_id='102290' OR json_extract_scalar(attribute1,'$.activityCfgID')='102290') ORDER BY created_at LIMIT 100"
(R/'activity_periods.sql').write_text(sql,encoding='utf-8');rows=m.query('activity_periods',sql,R);print('PERIODS',len(rows));print(json.dumps(rows,ensure_ascii=False))
