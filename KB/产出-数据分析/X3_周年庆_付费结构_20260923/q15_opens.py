# 福箱池1（09-04~09-14）每个开箱玩家：开箱次数 × 福箱线花费 × R级 —— 用来定传说/私密形态的累计门槛
import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; SV=g["_ANNIV_SERVERS"]; REV=g["REV_EXPR"]
box="'211110','211112','211114','211116','211118','211120','130063','130064','130065','130066','130067','130061','130062','211130','211133'"
r=execute_sql(f"""WITH op AS (SELECT user_id, sum(change_count) opens FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-09-04' AND '2026-09-15' AND change_type='2' AND asset_id='Item_1226' AND reason_id='activity_crafting'
  AND TRY_CAST(server_id AS INTEGER) IN ({SV}) GROUP BY 1),
sp AS (SELECT o.user_id, round(sum({REV}),2) rev FROM v1090.ods_user_order o
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-04' AND '2026-09-15' AND o.iap_id IN ({box})
  AND TRY_CAST(o.server_id AS INTEGER) IN ({SV}) GROUP BY 1),
rl AS {g['rl_join']('2026-09-03')}, lt AS {g['ltv_join']('2026-09-03')}
SELECT op.user_id, op.opens, coalesce(sp.rev,0) rev, COALESCE(rl.rb, CASE WHEN lt.ltv >= 1500 THEN '超R' WHEN lt.ltv >= 500 THEN '大R' WHEN lt.ltv >= 50 THEN '中R' WHEN lt.ltv > 0 THEN '小R' ELSE '非R' END) rb
FROM op LEFT JOIN sp ON op.user_id=sp.user_id LEFT JOIN rl ON op.user_id=rl.user_id LEFT JOIN lt ON op.user_id=lt.user_id
WHERE op.opens >= 500""","TRINO_HF")
json.dump(r,open("q15_opens.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(r))
