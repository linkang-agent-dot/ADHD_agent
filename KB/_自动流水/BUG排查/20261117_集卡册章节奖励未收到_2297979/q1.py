import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
q = """SELECT asset_id, change_type, reason_id, count(*) cnt, sum(TRY_CAST(change_count AS bigint)) total,
 max_by(TRY_CAST(balance AS bigint), created_at) last_bal, min(created_at) first_t, max(created_at) last_t
FROM v1090.ods_user_asset
WHERE partition_date>='2026-11-10' AND user_id='2297979'
 AND (asset_id LIKE 'Card_11232%' OR asset_id LIKE 'Card_11233%' OR asset_id IN ('Item_230014','Item_7001','Item_52003','Item_230015','Item_230012','Item_230013','Item_230016','Item_230017'))
GROUP BY 1,2,3 ORDER BY 1,2,3"""
rows = execute_sql(q, "TRINO_HF")
for r in rows: print(r['asset_id'], r['change_type'], r['reason_id'], r['cnt'], r['total'], r['last_bal'], str(r['first_t'])[:19], str(r['last_t'])[:19])
print(len(rows))
