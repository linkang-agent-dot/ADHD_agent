import sys, json
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
import importlib.util
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
SV=g["_ANNIV_SERVERS"]
W="partition_date BETWEEN '2026-09-04' AND '2026-09-23'"
r=execute_sql(f"""SELECT
 count(distinct CASE WHEN asset_id='Item_1226' AND reason_id='activity_crafting' AND partition_date<='2026-09-14' THEN user_id END) box_p1,
 count(distinct CASE WHEN asset_id='Item_1226' AND reason_id='activity_crafting' THEN user_id END) box_all,
 count(distinct CASE WHEN asset_id='Item_1214' THEN user_id END) marble,
 count(distinct CASE WHEN asset_id='Item_1226' AND reason_id='activity_crafting' AND partition_date<='2026-09-14' AND change_count>0 THEN user_id END) x
FROM v1090.ods_user_asset WHERE {W} AND change_type='2' AND TRY_CAST(server_id AS INTEGER) IN ({SV})
AND asset_id IN ('Item_1226','Item_1214')""","TRINO_HF")
act=execute_sql(f"""SELECT count(distinct user_id) au FROM v1090.ods_user_login WHERE {W} AND TRY_CAST(server_id AS INTEGER) IN ({SV})""","TRINO_HF")
out={"base":r,"active":act}
json.dump(out,open("q11_base.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(out)
