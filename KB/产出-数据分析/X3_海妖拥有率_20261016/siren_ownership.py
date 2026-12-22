# X3 海妖拥有率（下限）：近30天活跃 × 付费，拥有=碎片用于 mecha_skill_upgrade。用法: python siren_ownership.py [MAU起始日]
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
MAU_FROM = sys.argv[1] if len(sys.argv) > 1 else "2026-09-16"
SHARDS = "'Item_220002','Item_220003','Item_220004'"  # 提亚马特/阿斯忒里亚/斯库拉；新海妖上线后补碎片号
base = f"""
WITH mau AS (SELECT DISTINCT user_id FROM v1090.ods_user_login
             WHERE partition_date >= '{MAU_FROM}' AND TRY_CAST(server_id AS INTEGER) BETWEEN 1000 AND 1999),
rl AS (SELECT DISTINCT CAST(user_id AS varchar) user_id FROM v1090.dl_user_rlevel_all_info
       WHERE game_cd=1090 AND rlevel IN ('chaoR','daR','zhongR','xiaoR')
         AND partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090)),
u AS (SELECT m.user_id, (rl.user_id IS NOT NULL) payer FROM mau m LEFT JOIN rl ON CAST(m.user_id AS varchar)=rl.user_id),
own AS (SELECT DISTINCT asset_id a, user_id FROM v1090.ods_user_asset
        WHERE partition_date>='2026-07-01' AND change_type='2' AND reason_id='mecha_skill_upgrade' AND asset_id IN ({SHARDS}))
"""
den = execute_sql(base + "SELECT count(*) n, count_if(payer) np FROM u", "TRINO_HF")
rows = execute_sql(base + "SELECT o.a, count(*) n, count_if(u.payer) np FROM own o JOIN u ON o.user_id=u.user_id GROUP BY 1 ORDER BY 1", "TRINO_HF")
json.dump({"den": den, "rows": rows}, open("siren_own.json", "w", encoding="utf-8"), ensure_ascii=False)
print(den); [print(r) for r in rows]
