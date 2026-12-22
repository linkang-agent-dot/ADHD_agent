import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
q = """SELECT created_at, json_attrs FROM v1090.ods_pb_user_event WHERE partition_date>='2026-11-16' AND user_id='2297979'
 AND event_name='ui_win' AND (json_attrs LIKE '%CardOptional%' OR json_attrs LIKE '%CardBook%') ORDER BY created_at LIMIT 200"""
rows = execute_sql(q, "TRINO_HF")
print(json.loads(rows[0]['json_attrs']).keys())
for r in rows:
    d = json.loads(r['json_attrs'])
    names = [v for k,v in d.items() if isinstance(v,str) and ('Card' in v)]
    print(str(r['created_at'])[:19], names, d.get('last_ctrl'), d.get('dwell'))
