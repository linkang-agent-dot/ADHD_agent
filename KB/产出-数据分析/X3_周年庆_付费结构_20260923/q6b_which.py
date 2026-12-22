import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
sql="""
WITH c AS (SELECT user_id, timestamps t, partition_date p FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-08-01' AND '2026-09-23' AND reason_id='player_unlock_hero_skin_compensate' AND change_type='1'),
g AS (SELECT user_id, timestamps t, partition_date p, asset_id, reason_id, reason_sub_id FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-08-01' AND '2026-09-23' AND change_type='1' AND substr(asset_id,1,7)='Item_53')
SELECT g.asset_id, g.reason_id, g.reason_sub_id, count(*) n, count(distinct c.user_id) u, min(c.p) first_d, max(c.p) last_d
FROM c JOIN g ON c.user_id=g.user_id AND c.p=g.p AND abs(c.t-g.t)<=2
GROUP BY 1,2,3 ORDER BY 4 DESC
"""
r=execute_sql(sql,"TRINO_HF")
json.dump(r,open("q6b.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
open("q6b_out.txt","w",encoding="utf-8").write("\n".join(map(str,r)))
print(len(r))
