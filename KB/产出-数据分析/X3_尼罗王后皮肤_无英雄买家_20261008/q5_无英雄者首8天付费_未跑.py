import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
T='v1090.ods_user_asset'
sql=f"""WITH b AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id='Item_5302301' AND change_type='1' AND reason_id='activity_exchange' AND partition_date>='2026-09-20'),
h AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id LIKE 'Item_50023%' AND change_type='1' AND partition_date>='2024-01-01'),
nh AS (SELECT b.user_id FROM b LEFT JOIN h ON b.user_id=h.user_id WHERE h.user_id IS NULL),
f AS (SELECT user_id, min(created_at) t0 FROM {T} WHERE user_id IN (SELECT user_id FROM nh) AND partition_date>='2024-01-01' GROUP BY 1),
p AS (SELECT f.user_id, sum(case when o.created_at < f.t0 + interval '8' day then o.pay_price else 0 end) w8, sum(o.pay_price) tot
      FROM f LEFT JOIN v1090.ods_user_order o ON o.user_id=f.user_id AND o.pay_status=1 GROUP BY 1)
SELECT case when w8>=599.99 then 'a_首8天>=599.99' when w8>=100 then 'b_100-600' when w8>0 then 'c_0-100' else 'd_首8天0元' end bucket,
 count(*) n, approx_percentile(tot,0.5) med_total FROM p GROUP BY 1 ORDER BY 1"""
print(json.dumps(execute_sql(sql,'TRINO_HF'),ensure_ascii=False))
