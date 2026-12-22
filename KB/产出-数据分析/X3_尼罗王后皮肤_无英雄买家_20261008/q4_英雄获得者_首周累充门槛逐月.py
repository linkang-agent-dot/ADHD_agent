import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
T='v1090.ods_user_asset'
sql=f"""WITH g AS (SELECT user_id, min(created_at) th FROM {T} WHERE asset_id='Item_50023' AND change_type='1' AND reason_id='activity_reward' AND partition_date>='2024-01-01' GROUP BY 1),
f AS (SELECT user_id, min(created_at) t0 FROM {T} WHERE user_id IN (SELECT user_id FROM g) AND partition_date>='2024-01-01' GROUP BY 1),
p AS (SELECT g.user_id, sum(o.pay_price) cum FROM g JOIN v1090.ods_user_order o ON o.user_id=g.user_id AND o.pay_status=1 AND o.created_at<=g.th + interval '1' minute GROUP BY 1)
SELECT substr(cast(g.th as varchar),1,7) m, count(*) n,
 approx_percentile(date_diff('hour',f.t0,g.th)/24.0,0.5) med_day, max(date_diff('hour',f.t0,g.th)/24.0) max_day,
 min(p.cum) min_cum, approx_percentile(p.cum,0.1) p10_cum, approx_percentile(p.cum,0.5) med_cum
FROM g JOIN f ON g.user_id=f.user_id LEFT JOIN p ON g.user_id=p.user_id GROUP BY 1 ORDER BY 1"""
for r in execute_sql(sql,'TRINO_HF'): print(r)
