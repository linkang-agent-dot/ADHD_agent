import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
for t in ['ods_ingame_mail','ods_pb_in_game_mail']:
    try:
        rows = execute_sql(f"SELECT * FROM v1090.{t} WHERE partition_date>='2026-11-16' AND user_id='2297979' LIMIT 40", "TRINO_HF")
        print('==', t, len(rows))
        for r in rows: print({k:v for k,v in r.items() if v not in (None,'')})
    except Exception as e: print(t, 'ERR', str(e)[:200])
q = """SELECT created_at, json_attrs FROM v1090.ods_pb_user_event WHERE partition_date>='2026-11-16' AND user_id='2297979'
 AND event_name='ui_win' AND (json_attrs LIKE '%CardOptional%' OR json_attrs LIKE '%CardBook%') ORDER BY created_at LIMIT 80"""
for r in execute_sql(q, "TRINO_HF"): print(str(r['created_at'])[:19], r['json_attrs'][:200])
