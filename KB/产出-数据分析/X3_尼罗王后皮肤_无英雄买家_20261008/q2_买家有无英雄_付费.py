import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
def run(name,sql):
    r=execute_sql(sql,'TRINO_HF'); print('=====',name); print(json.dumps(r,ensure_ascii=False)[:5000])
T='v1090.ods_user_asset'
run('hero_activity_reward_by_month',f"""SELECT substr(partition_date,1,7) m,count(distinct user_id) u, min(player_level) minlv
FROM {T} WHERE asset_id='Item_50023' AND change_type='1' AND reason_id='activity_reward' AND partition_date>='2025-01-01' GROUP BY 1 ORDER BY 1""")
run('hero_in_activity_result',f"""SELECT json_extract_scalar(attribute1,'$.activityCfgID') aid, activity_step, count(distinct user_id) u
FROM v1090.ods_user_activity_result WHERE reward LIKE '%_50023"%' AND partition_date>='2025-01-01' GROUP BY 1,2 ORDER BY 3 DESC LIMIT 20""")
run('buyers_vs_hero',f"""WITH b AS (SELECT DISTINCT user_id,server_id FROM {T} WHERE asset_id='Item_5302301' AND change_type='1' AND reason_id='activity_exchange' AND partition_date>='2026-09-20'),
h AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id LIKE 'Item_50023%' AND change_type='1' AND partition_date>='2025-01-01'),
p AS (SELECT user_id,sum(pay_price) usd FROM v1090.ods_user_order WHERE pay_status=1 GROUP BY 1)
SELECT (h.user_id IS NOT NULL) has_hero, count(*) n, approx_percentile(coalesce(p.usd,0),0.5) med_usd, sum(case when coalesce(p.usd,0)=0 then 1 else 0 end) zero_pay
FROM b LEFT JOIN h ON b.user_id=h.user_id LEFT JOIN p ON b.user_id=p.user_id GROUP BY 1""")
