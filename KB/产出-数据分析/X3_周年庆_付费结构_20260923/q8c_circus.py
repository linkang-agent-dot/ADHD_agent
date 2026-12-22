import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; RCa=RC.replace("o.","a."); CS=g["_CIRCUS_SERVERS"]; REV=g["REV_EXPR"]
out={}
out["user"]=execute_sql(f"""SELECT a.user_id, {RCa} rb, sum(a.change_count) n,
 sum(CASE WHEN a.reason_id='buy_gift' THEN a.change_count ELSE 0 END) n_pay,
 sum(CASE WHEN a.reason_id='activity_exchange' THEN a.change_count ELSE 0 END) n_ex
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-07-30')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-07-30')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-07-31' AND '2026-08-31' AND a.change_type='1' AND a.asset_id='Item_180084'
AND TRY_CAST(a.server_id AS INTEGER) IN ({CS}) GROUP BY 1,2""","TRINO_HF")
ids=",".join(f"'{i}'" for i in range(2801012,2801023))
out["pay"]=execute_sql(f"""SELECT o.iap_id, {RC} rb, round(sum({REV}),0) rev, count(*) n, count(distinct o.user_id) u
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join']('2026-07-30')} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-07-30')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-07-31' AND '2026-08-14' AND o.iap_id IN ({ids})
AND TRY_CAST(o.server_id AS INTEGER) IN ({CS}) GROUP BY 1,2""","TRINO_HF")
out["den"]=execute_sql(f"""SELECT {RC} rb, count(distinct o.user_id) payers FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join']('2026-07-30')} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-07-30')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-07-31' AND '2026-08-14' AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'
AND TRY_CAST(o.server_id AS INTEGER) IN ({CS}) GROUP BY 1""","TRINO_HF")
# 周年 W1/W2 成就礼包按 R（09-03 快照）
ids2=",".join(f"'{i}'" for i in list(range(2801030,2801036))+list(range(2801041,2801047)))
out["pay_ann"]=execute_sql(f"""SELECT o.iap_id, {RC} rb, round(sum({REV}),0) rev, count(*) n, count(distinct o.user_id) u
FROM v1090.ods_user_order o
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON o.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND o.iap_id IN ({ids2})
AND TRY_CAST(o.server_id AS INTEGER) IN ({g['_ANNIV_SERVERS']}) GROUP BY 1,2""","TRINO_HF")
json.dump(out,open("q8c_circus.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print({k:len(v) for k,v in out.items()})
