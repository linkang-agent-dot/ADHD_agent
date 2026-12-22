import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
SV=g["_ANNIV_SERVERS"]; REV=g["REV_EXPR"]
mar="'231602','231604','231606','231608','231610','231612','820021','820022','820029'"
def q(cond):
    return execute_sql(f"""WITH w AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset
  WHERE partition_date BETWEEN '2026-09-14' AND '2026-09-23' AND change_type='1' AND {cond} AND TRY_CAST(server_id AS INTEGER) IN ({SV})),
sp AS (SELECT o.user_id, sum({REV}) rev FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-14' AND '2026-09-21'
  AND o.iap_id IN ({mar}) AND TRY_CAST(o.server_id AS INTEGER) IN ({SV}) GROUP BY 1)
SELECT w.user_id, coalesce(sp.rev,0) rev FROM w LEFT JOIN sp ON w.user_id=sp.user_id""","TRINO_HF")
out={"主城1周年返场(高级商店)":q("asset_id='Item_81111' AND reason_id='shopitem_buy_item'"),
     "黑帆航迹(弹珠任务)":q("asset_id='Item_15170' AND reason_id='actv_marble_task_reward'"),
     "黑帆航迹(宝箱)":q("asset_id='Item_15170' AND reason_id='use_item'"),
     "黑帆掠夺者(宝箱)":q("asset_id='Item_15165' AND reason_id='use_item'")}
L=[]
for k,v in out.items():
    r=sorted(float(x["rev"]) for x in v)
    if r: L.append(f"{k}: {len(r)}人 最少${r[0]:.0f} 中位${r[len(r)//2]:.0f} 最多${r[-1]:.0f} 0元人数{sum(1 for x in r if x==0)}")
open("q12_out.txt","w",encoding="utf-8").write("\n".join(L))
