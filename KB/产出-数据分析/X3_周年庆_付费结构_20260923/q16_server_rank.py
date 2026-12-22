# 福箱池1（09-04~09-14）每服开箱排名 —— 用来估「本服榜前3 + 上榜门槛 $300」能发出多少张传说
import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
SV=g["_ANNIV_SERVERS"]; REV=g["REV_EXPR"]
box="'211110','211112','211114','211116','211118','211120','130063','130064','130065','130066','130067','130061','130062','211130','211133'"
r=execute_sql(f"""WITH op AS (SELECT server_id, user_id, sum(change_count) opens FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-09-04' AND '2026-09-15' AND change_type='2' AND asset_id='Item_1226' AND reason_id='activity_crafting'
  AND TRY_CAST(server_id AS INTEGER) IN ({SV}) GROUP BY 1,2),
sp AS (SELECT o.user_id, round(sum({REV}),2) rev FROM v1090.ods_user_order o
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-04' AND '2026-09-15' AND o.iap_id IN ({box})
  AND TRY_CAST(o.server_id AS INTEGER) IN ({SV}) GROUP BY 1),
rk AS (SELECT op.*, coalesce(sp.rev,0) rev, row_number() OVER (PARTITION BY op.server_id ORDER BY op.opens DESC) rn FROM op LEFT JOIN sp ON op.user_id=sp.user_id)
SELECT server_id, user_id, opens, rev, rn FROM rk WHERE rn<=5""","TRINO_HF")
json.dump(r,open("q16_server_rank.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
print(len(r))
