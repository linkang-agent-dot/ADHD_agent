import sys,json,requests
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts');from _datain_api import execute_sql
p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118/evidence');sql="SELECT created_at, activity_id, activity_type, activity_start_time, activity_end_time, attribute1 FROM v1090.ods_user_activity WHERE user_id='1022870' AND partition_date BETWEEN '2026-10-29' AND '2026-11-07' AND attribute1 LIKE '%101042%' ORDER BY created_at LIMIT 100";(p/'activity_window.sql').write_text(sql,encoding='utf-8');d=execute_sql(sql,'TRINO_HF');(p/'activity_window.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,default=str),encoding='utf-8');print('activity',json.dumps(d,ensure_ascii=False,default=str)[:3000])
