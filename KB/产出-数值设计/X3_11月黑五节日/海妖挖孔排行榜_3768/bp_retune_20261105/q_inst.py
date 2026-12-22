import sys
sys.path.insert(0, r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
for r in execute_sql("""SELECT activity_start_time st, activity_end_time et, count(DISTINCT server_id) sv, count(DISTINCT target_id) u,
   avg(activity_step) avg_lv, sum(CASE WHEN activity_step>=20 THEN 1 ELSE 0 END) full_n
  FROM (SELECT target_id, server_id, activity_start_time, activity_end_time, max(activity_step) activity_step FROM v1090.ods_user_activity
        WHERE partition_date>='2026-09-01' AND json_extract_scalar(attribute1,'$.activityCfgID')='102270' GROUP BY 1,2,3,4)
  GROUP BY 1,2 ORDER BY 1""",'TRINO_HF'): print(r)
