import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; SV=g["_ANNIV_SERVERS"]; REV=g["REV_EXPR"]
box="'211110','211112','211114','211116','211118','211120','130063','130064','130065','130066','130067','130061','130062','211130','211133'"
r=execute_sql(f"""WITH w AS (SELECT user_id, reason_id, min(created_at) t FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-09-04' AND '2026-09-23' AND change_type='1' AND asset_id='Item_5304302'
  AND TRY_CAST(server_id AS INTEGER) IN ({SV}) GROUP BY 1,2),
op AS (SELECT user_id, sum(change_count) opens FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-09-04' AND '2026-09-15' AND change_type='2' AND asset_id='Item_1226' AND reason_id='activity_crafting'
  AND TRY_CAST(server_id AS INTEGER) IN ({SV}) GROUP BY 1),
sp AS (SELECT o.user_id, {RC} rb, round(sum({REV}),0) rev FROM v1090.ods_user_order o
  LEFT JOIN {g['rl_join']('2026-09-03')} rl ON o.user_id=rl.user_id
  LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON o.user_id=lt.user_id
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-04' AND '2026-09-15' AND o.iap_id IN ({box})
  AND TRY_CAST(o.server_id AS INTEGER) IN ({SV}) GROUP BY 1,2)
SELECT w.user_id, w.reason_id, w.t, coalesce(op.opens,0) opens, coalesce(sp.rev,0) rev, sp.rb
FROM w LEFT JOIN op ON w.user_id=op.user_id LEFT JOIN sp ON w.user_id=sp.user_id""","TRINO_HF")
json.dump(r,open("q10_legend.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
L=[]
for rid in ["activity_reward","activity_crafting_reward"]:
    rr=[x for x in r if x["reason_id"]==rid]
    op=sorted(int(x["opens"]) for x in rr); rv=sorted(float(x["rev"]) for x in rr)
    L.append(f"{rid}: {len(rr)}人 开箱次数 最少{op[0]} 中位{op[len(op)//2]} | 福箱线花费 最少${rv[0]:.0f} 中位${rv[len(rv)//2]:.0f} 最多${rv[-1]:.0f} ≥5000次:{sum(1 for o in op if o>=5000)}")
    L.append("   明细(开箱,花费): "+", ".join(f"({int(x['opens'])},{float(x['rev']):.0f})" for x in sorted(rr,key=lambda x:int(x['opens']))))
open("q10_out.txt","w",encoding="utf-8").write("\n".join(L))
