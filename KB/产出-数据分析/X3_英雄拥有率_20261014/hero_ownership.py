# X3 金色英雄拥有率：近30天活跃玩家口径，分「全部 / 付费(有R级) / 老服(开服≥75天)」。
# 用法: python hero_ownership.py   → 输出 hero_ownership.json + 控制台表
import sys, json
sys.path.insert(0, r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
GOLD = [1008,1009,1010,1014,1017,1018,1022,1023,1025,1026,1027,1028,1030,1031,1032,1033,1034,1035,1036,
        1040,1041,1042,1043,1044,1045,1046,1047,1048,1049,1050,1051,1052,1055,1056,1058,1059]
keys = ",".join(f"'Item_50{h-1000:03d}'" for h in GOLD)
MAU_FROM, MATURE = "2026-09-14", "2026-07-31"
base = f"""
WITH mau AS (SELECT DISTINCT user_id, server_id FROM v1090.ods_user_login
             WHERE partition_date >= '{MAU_FROM}' AND TRY_CAST(server_id AS INTEGER) BETWEEN 1000 AND 1999),
srv AS (SELECT server_id, min(partition_date) d0 FROM v1090.ods_user_login
        WHERE TRY_CAST(server_id AS INTEGER) BETWEEN 1000 AND 1999 GROUP BY 1),
rl AS (SELECT DISTINCT CAST(user_id AS varchar) user_id FROM v1090.dl_user_rlevel_all_info
       WHERE game_cd=1090 AND rlevel IN ('chaoR','daR','zhongR','xiaoR')
         AND partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090)),
u AS (SELECT m.user_id, (rl.user_id IS NOT NULL) payer, (s.d0 <= '{MATURE}') mature
      FROM mau m JOIN srv s ON m.server_id=s.server_id LEFT JOIN rl ON CAST(m.user_id AS varchar)=rl.user_id),
own AS (SELECT DISTINCT substr(asset_id,1,10) h, user_id FROM v1090.ods_user_asset
        WHERE change_type='1' AND substr(asset_id,1,10) IN ({keys}))
"""
den = execute_sql(base + "SELECT count(*) n, count_if(payer) np, count_if(mature) nm, count_if(payer AND mature) npm FROM u", "TRINO_HF")
rows = execute_sql(base + """SELECT o.h, count(*) n, count_if(u.payer) np, count_if(u.mature) nm, count_if(u.payer AND u.mature) npm
  FROM own o JOIN u ON o.user_id=u.user_id GROUP BY 1 ORDER BY 1""", "TRINO_HF")
json.dump({"den": den, "rows": rows}, open("hero_ownership.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(den); print(len(rows)); print(rows[:3])
