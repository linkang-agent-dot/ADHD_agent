import sys,json
sys.path.insert(0,r'C:\ADHD_agent\skills\ai-to-sql\scripts')
from _datain_api import execute_sql
def run(name,sql):
    r=execute_sql(sql,'TRINO_HF')
    print('=====',name); print(json.dumps(r,ensure_ascii=False)[:6000])
T='v1090.ods_user_asset'
run('skin_gain_by_reason',f"""SELECT reason_id,reason_sub_id,count(*) n,count(distinct user_id) u,min(created_at) mi,max(created_at) ma
FROM {T} WHERE asset_id='Item_5302301' AND change_type='1' AND partition_date>='2026-01-01' GROUP BY 1,2 ORDER BY 3 DESC""")
run('hero_gain_by_reason',f"""SELECT asset_id,reason_id,reason_sub_id,count(distinct user_id) u
FROM {T} WHERE asset_id LIKE 'Item_50023%' AND change_type='1' AND partition_date>='2025-01-01' GROUP BY 1,2,3 ORDER BY 4 DESC LIMIT 60""")
