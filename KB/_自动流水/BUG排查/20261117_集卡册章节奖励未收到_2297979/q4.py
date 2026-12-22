import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
for r in execute_sql("SHOW TABLES FROM v1090 LIKE '%mail%'", "TRINO_HF"): print(r)
q = """SELECT event_name, count(*) c, min(created_at) a, max(created_at) b FROM v1090.ods_pb_user_event
WHERE partition_date>='2026-11-16' AND user_id='2297979' GROUP BY 1 ORDER BY 2 DESC LIMIT 60"""
for r in execute_sql(q, "TRINO_HF"): print(r)
