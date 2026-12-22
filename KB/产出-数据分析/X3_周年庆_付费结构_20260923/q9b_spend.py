import sys, json, importlib.util
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec=importlib.util.spec_from_file_location("d",r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
s=open(spec.origin,encoding="utf-8").read()
g={"__file__":spec.origin};exec(s.split("def query(sql")[0].replace("import _anniv_bug_digest as bugdigest",""),g)
exec("def rl_join"+s.split("def rl_join")[1].split("def query_by_r")[0],g)
RC=g["RCLASS"]; SV=g["_ANNIV_SERVERS"]; REV=g["REV_EXPR"]
mar="'231602','231604','231606','231608','231610','231612','820021','820022','820029'"
r=execute_sql(f"""WITH w AS (SELECT user_id, max(CASE WHEN reason_id='Mail' THEN 1 ELSE 0 END) by_rank
  FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-09-14' AND '2026-09-23' AND change_type='1'
  AND asset_id='Item_15165' AND TRY_CAST(server_id AS INTEGER) IN ({SV}) GROUP BY 1),
sp AS (SELECT o.user_id, {RC} rb, round(sum({REV}),0) rev FROM v1090.ods_user_order o
  LEFT JOIN {g['rl_join']('2026-09-03')} rl ON o.user_id=rl.user_id
  LEFT JOIN {g['ltv_join']('2026-09-03')} lt ON o.user_id=lt.user_id
  WHERE o.pay_status=1 AND o.partition_date BETWEEN '2026-09-14' AND '2026-09-21' AND o.iap_id IN ({mar})
  AND TRY_CAST(o.server_id AS INTEGER) IN ({SV}) GROUP BY 1,2)
SELECT sp.user_id, sp.rb, sp.rev, coalesce(w.by_rank,-1) got FROM sp LEFT JOIN w ON sp.user_id=w.user_id""","TRINO_HF")
json.dump(r,open("q9b.json","w",encoding="utf-8"),ensure_ascii=False,default=str)
rows=sorted(r,key=lambda x:-float(x["rev"]))
L=[f"弹珠线(连锁+星光BP)买家 {len(rows)} 总${sum(float(x['rev']) for x in rows):.0f}"]
for lab,f in [("榜奖拿到",1),("宝箱拿到",0),("没拿到",-1)]:
    rr=[float(x["rev"]) for x in rows if int(x["got"])==f]
    if rr: L.append(f"{lab}: {len(rr)}人 人均${sum(rr)/len(rr):.0f} 最少${min(rr):.0f} 最多${max(rr):.0f}")
L.append("Top30 花费: "+", ".join(f"{float(x['rev']):.0f}({'榜' if int(x['got'])==1 else '箱' if int(x['got'])==0 else '-'},{x['rb']})" for x in rows[:30]))
open("q9b_out.txt","w",encoding="utf-8").write("\n".join(L))
