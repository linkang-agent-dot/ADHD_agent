# -*- coding: utf-8 -*-
"""周年大富翁 W1/W2/W3 三期逐期付费 + 逐日衰减。口径同 x3_anniversary_daily（UTC日切/REV）。
服段=三期共同服 93 个（96 服剔 2610/2620/2630）。各期 SKU 按配置 AchievePack 108/107/109 + 共用件按期窗分账。
换期复跑：改 PERIODS。"""
import sys, json, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
from _datain_api import execute_sql
import x3_anniversary_daily as A
REV=A.REV_EXPR; UD=A.UD
SERVERS=[s for s in A._ANNIV_SERVERS.split(",") if s not in ("2610","2620","2630")]
SF=f"AND TRY_CAST(o.server_id AS INTEGER) IN ({','.join(SERVERS)})"
SHARED=dict(bp=[130057,130058,130059,130060,130068,130069,130076,130077], piggy=[280002,280004,280005],
            compass=[207104,207106,207108,207110,207112], ticket=[13017,13018,13019,13020,13039])
PERIODS={
 "W1凌霜102806": dict(ach=list(range(2801030,2801036)), d0="2026-09-07", d1="2026-09-13"),
 "W2赛米拉102805": dict(ach=list(range(2801041,2801047)), d0="2026-09-16", d1="2026-09-20", skin=[106106]),
 "W3柳柳102807": dict(ach=list(range(2801052,2801058)), d0="2026-09-21", d1="2026-09-27"),
}
ids=lambda l: ",".join(f"'{x}'" for x in l)
out=dict(servers=len(SERVERS), periods={})
for name,p in PERIODS.items():
    fams=dict(ach=p["ach"], **SHARED)
    if p.get("skin"): fams["skin"]=p["skin"]
    where=f"o.pay_status=1 AND {A.utc_range_where(p['d0'],p['d1'])} {SF}"
    allids=[x for l in fams.values() for x in l]
    fam="CASE "+" ".join(f"WHEN o.iap_id IN ({ids(l)}) THEN '{k}'" for k,l in fams.items())+" END"
    # 逐日×家族
    daily=execute_sql(f"""SELECT {UD} d, {fam} fam, round(sum({REV}),2) rev, count(distinct o.user_id) u, count(*) n
      FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1,2 ORDER BY 1,2""","TRINO_HF") or []
    # 逐日：大富翁买家（去重）+ 全游戏付费人数（分母）
    dmb=execute_sql(f"""SELECT {UD} d, count(distinct o.user_id) u, round(sum({REV}),2) rev FROM v1090.ods_user_order o
      WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1 ORDER BY 1""","TRINO_HF") or []
    dpay=execute_sql(f"""SELECT {UD} d, count(distinct o.user_id) p, round(sum({REV}),2) rev FROM v1090.ods_user_order o
      WHERE {where} GROUP BY 1 ORDER BY 1""","TRINO_HF") or []
    # 每人（整期，用于买家/ARPPU/分布/复购）
    per=execute_sql(f"""SELECT o.user_id, round(sum({REV}),2) total, count(*) n, min({UD}) first_d
      FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1""","TRINO_HF") or []
    # 每档（整期）
    sku=execute_sql(f"""SELECT o.iap_id, {fam} fam, round(sum({REV}),2) rev, count(distinct o.user_id) u, count(*) n
      FROM v1090.ods_user_order o WHERE {where} AND o.iap_id IN ({ids(allids)}) GROUP BY 1,2 ORDER BY 2,1""","TRINO_HF") or []
    out["periods"][name]=dict(win=[p["d0"],p["d1"]], fams=list(fams), daily=daily, dmb=dmb, dpay=dpay, per=per, sku=sku)
    print(name, "per-user rows", len(per), "daily", len(daily))
json.dump(out, open(r"C:\ADHD_agent\KB\产出-数据分析\X3_周年庆_大富翁三期衰减_20260923\mono_decay_raw.json","w",encoding="utf-8"), ensure_ascii=False, default=str)
