import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
W="a.partition_date BETWEEN '2026-09-04' AND '2026-09-23'"
r=execute_sql(f"""SELECT split_part(a.asset_id,'_',1) pre, count(*) tx, count(distinct a.asset_id) n_asset, count(distinct a.user_id) u
FROM v1090.ods_user_asset a WHERE {W} AND a.change_type='1' AND split_part(a.asset_id,'_',1)<>'Item' GROUP BY 1 ORDER BY 2 DESC""","TRINO_HF")
open("q5_probe.txt","w",encoding="utf-8").write("\n".join(map(str,r)))
