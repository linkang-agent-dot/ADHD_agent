import json,os,sys,winreg
from pathlib import Path
here=Path(__file__).resolve().parent
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['DATAIN_API_KEY']=winreg.QueryValueEx(k,'DATAIN_API_KEY')[0]
sys.path.insert(0,r'C:\ADHD_agent\.agents\skills\ai-to-sql\scripts')
from query_trino import execute_sql
sql="SELECT min(partition_date) first_day,max(partition_date) last_day FROM iceberg.v1090.ods_user_asset WHERE partition_date>='2026-11-11'"
try:result={'sql':sql,'result':execute_sql(sql,10,'TRINO_HF')}
except Exception as e:result={'sql':sql,'error':str(e)}
(here/'datain_asset_freshness.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,default=str))
