import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
SV=g["_ANNIV_SERVERS"]
W=f"partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND TRY_CAST(server_id AS INTEGER) IN ({SV})"
out={}
out["box"]=execute_sql(f"""SELECT change_type, reason_id, count(distinct user_id) u, sum(change_count) n FROM v1090.ods_user_asset
WHERE {W} AND asset_id='Item_1231' GROUP BY 1,2""","TRINO_HF")
# 同一玩家同一时刻（±2s）开宝箱得到的东西 = 宝箱产出
out["yield"]=execute_sql(f"""WITH b AS (SELECT user_id, timestamps t, partition_date p, change_count k FROM v1090.ods_user_asset
  WHERE {W} AND asset_id='Item_1231' AND change_type='2' AND reason_id='use_item'),
y AS (SELECT user_id, timestamps t, partition_date p, asset_id, change_count c FROM v1090.ods_user_asset
  WHERE {W} AND change_type='1' AND reason_id='use_item' AND asset_id IN ('Item_1214','Item_1218','Item_52003','Item_19003','Item_166004','Item_55101','Item_15170','Item_15165'))
SELECT y.asset_id, count(*) rows_, count(distinct y.user_id) u, sum(y.c) amt FROM b JOIN y ON b.user_id=y.user_id AND b.p=y.p AND abs(b.t-y.t)<=2
GROUP BY 1""","TRINO_HF")
json.dump(out,open("q13_box.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
open("q13_box_out.txt","w",encoding="utf-8").write("\n".join(map(str,out["box"]+["--"]+out["yield"])))
