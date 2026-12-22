import sys
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
q = """SELECT created_at, mail_id, mail_type, mail_action_type, reward_list FROM v1090.ods_ingame_mail
WHERE partition_date>='2026-11-16' AND server_id='2440' AND receiver LIKE '%2297979%' ORDER BY created_at"""
for r in execute_sql(q, "TRINO_HF"): print(r)
q = """SELECT partition_date, count(*) c, count(distinct receiver) u, max(created_at) m FROM v1090.ods_ingame_mail
WHERE partition_date>='2026-11-14' AND mail_id='17120000' GROUP BY 1 ORDER BY 1"""
for r in execute_sql(q, "TRINO_HF"): print('17120000', r)
