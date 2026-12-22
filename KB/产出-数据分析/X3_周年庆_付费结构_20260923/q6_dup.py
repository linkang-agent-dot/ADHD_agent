import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"].replace("o.","a."); SV=g["_ANNIV_SERVERS"]
out={}
# 1) 周年窗口 96 服，按 reason × R
out["anniv"]=execute_sql(f"""SELECT a.reason_id, {RC} rb, count(*) tx, count(distinct a.user_id) u, sum(a.change_count) gem
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND a.asset_id='Item_1002' AND a.change_type='1'
AND lower(a.reason_id) LIKE '%compensate%' AND TRY_CAST(a.server_id AS INTEGER) IN ({SV})
GROUP BY 1,2""","TRINO_HF")
# 2) 全服近 180 天，按月 × reason（盘子有多大）
out["hist"]=execute_sql("""SELECT substr(a.partition_date,1,7) m, a.reason_id, count(*) tx, count(distinct a.user_id) u, sum(a.change_count) gem
FROM v1090.ods_user_asset a
WHERE a.partition_date BETWEEN '2026-03-01' AND '2026-09-23' AND a.asset_id='Item_1002' AND a.change_type='1'
AND lower(a.reason_id) LIKE '%compensate%' GROUP BY 1,2""","TRINO_HF")
json.dump(out,open("q6_dup.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
L=["## 周年 96 服 09-04~09-23"]+[str(x) for x in sorted(out["anniv"],key=lambda x:-float(x["gem"]))]
L+=["## 全服按月"]+[str(x) for x in sorted(out["hist"],key=lambda x:(x["m"],-float(x["gem"])))]
open("q6_out.txt","w",encoding="utf-8").write("\n".join(L))
print(len(out["anniv"]),len(out["hist"]))
