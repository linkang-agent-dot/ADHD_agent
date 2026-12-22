import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; SV=g["_ANNIV_SERVERS"]
W="a.partition_date BETWEEN '2026-09-04' AND '2026-09-23'"
probe=execute_sql(f"""SELECT a.asset_id, a.reason_id, count(*) tx, count(distinct a.user_id) u, sum(a.change_count) amt
FROM v1090.ods_user_asset a WHERE {W} AND a.change_type='2' AND a.asset_id IN ('Item_1227','Item_1215','Item_1218','Item_1202')
AND TRY_CAST(a.server_id AS INTEGER) IN ({SV}) GROUP BY 1,2 ORDER BY 5 DESC""","TRINO_HF")
ex=execute_sql(f"""SELECT a.asset_id, a.reason_id, a.reason_sub_id, {RC.replace('o.','a.')} rb, count(*) tx, count(distinct a.user_id) u, sum(a.change_count) amt
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON a.user_id=lt.user_id
WHERE {W} AND a.change_type='2' AND a.asset_id IN ('Item_1227','Item_1215','Item_1218','Item_1202')
AND a.reason_id NOT IN ('activity_crafting') AND TRY_CAST(a.server_id AS INTEGER) IN ({SV})
GROUP BY 1,2,3,4""","TRINO_HF")
json.dump({"probe":probe,"ex":ex},open("q4_ex.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
open("q4_probe.txt","w",encoding="utf-8").write("\n".join(map(str,probe)))
print(len(probe),len(ex))
