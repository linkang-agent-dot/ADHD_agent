import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
for t in ['ods_ingame_mail','ods_pb_in_game_mail','ods_user_email']:
    try:
        r = execute_sql(f"SELECT * FROM v1090.{t} WHERE partition_date='2026-11-16' LIMIT 1", "TRINO_HF")
        print(t, r[0] if r else 'empty')
    except Exception as e: print(t,'ERR',str(e)[:150])
