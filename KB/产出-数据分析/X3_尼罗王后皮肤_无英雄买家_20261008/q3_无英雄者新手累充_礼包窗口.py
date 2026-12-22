import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
def run(name,sql):
    r=execute_sql(sql,'TRINO_HF'); print('=====',name); print(json.dumps(r,ensure_ascii=False)[:5000])
T='v1090.ods_user_asset'
B=f"""b AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id='Item_5302301' AND change_type='1' AND reason_id='activity_exchange' AND partition_date>='2026-09-20'),
h AS (SELECT DISTINCT user_id FROM {T} WHERE asset_id LIKE 'Item_50023%' AND change_type='1' AND partition_date>='2025-01-01'),
nh AS (SELECT b.user_id FROM b LEFT JOIN h ON b.user_id=h.user_id WHERE h.user_id IS NULL)"""
run('nohero_newbie_recharge',f"""WITH {B},
a AS (SELECT user_id, max(activity_step) mx FROM v1090.ods_user_activity_result WHERE json_extract_scalar(attribute1,'$.activityCfgID')='101108' AND partition_date>='2025-01-01' GROUP BY 1)
SELECT coalesce(cast(a.mx as varchar),'未领过任何档') max_step, count(*) n FROM nh LEFT JOIN a ON nh.user_id=a.user_id GROUP BY 1 ORDER BY 2 DESC""")
run('pack19290_window',f"""SELECT min(created_at) mi,max(created_at) ma,count(distinct user_id) u, count(distinct server_id) s FROM v1090.ods_user_order WHERE iap_id='19290' AND pay_status=1""")

run('nohero_first_pay_month',f"""WITH {B}, f AS (SELECT o.user_id, min(o.created_at) fp FROM v1090.ods_user_order o JOIN nh ON o.user_id=nh.user_id WHERE o.pay_status=1 GROUP BY 1)
SELECT substr(cast(fp as varchar),1,7) m, count(*) n FROM f GROUP BY 1 ORDER BY 1""")
