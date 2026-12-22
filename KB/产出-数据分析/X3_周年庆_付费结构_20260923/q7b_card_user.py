import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"].replace("o.","a."); SV=g["_ANNIV_SERVERS"]
cards="'Item_180090','Item_180085','Item_180087','Item_180091'"
r=execute_sql(f"""SELECT a.user_id, a.asset_id, {RC} rb,
 sum(a.change_count) n,
 sum(CASE WHEN a.reason_id='buy_gift' THEN a.change_count ELSE 0 END) n_pay,
 sum(CASE WHEN a.reason_id='activity_exchange' THEN a.change_count ELSE 0 END) n_ex
FROM v1090.ods_user_asset a
LEFT JOIN {g['rl_join']('2026-09-03')} rl ON a.user_id=rl.user_id
LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON a.user_id=lt.user_id
WHERE a.partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND a.change_type='1' AND a.asset_id IN ({cards})
AND TRY_CAST(a.server_id AS INTEGER) IN ({SV}) GROUP BY 1,2,3""","TRINO_HF")
json.dump(r,open("q7b_card_user.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(r))
