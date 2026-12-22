# -*- coding: utf-8 -*-
"""万圣预购（卖主城皮肤 南瓜灯岬，19400 $99.99）vs 周年寻宝（外圈内圈，内圈大奖 = 主城皮肤 星辉蛋糕城 81157）→ cmp_treasure.json
寻宝 SKU / 服段沿用 KB/产出-数据分析/X3_周年庆_主城皮肤投放对比_20261008（q_skin2.py）与 x3_anniversary_daily.py 的 _ANNIV_SERVERS；
窗口 = 寻宝 SKU 在 96 服的首单 → 末单（由数据定，打印出来人工核）；R 级 = 窗口开始前一天快照；分母 = 窗口付费人（96 服）。"""
import sys, json, os, importlib.util, datetime as dt, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts")
from _datain_api import execute_sql
spec = importlib.util.spec_from_file_location("an", r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py")
an = importlib.util.module_from_spec(spec); spec.loader.exec_module(an)
D = os.path.dirname(os.path.abspath(__file__))
SRV = [s.strip() for s in an._ANNIV_SERVERS.split(",") if s.strip()]
TB = [str(i) for i in range(81341, 81350)] + ["81323", "81324", "81325"] + [str(i) for i in range(130079, 130084)]
q = lambda xs: ",".join(f"'{x}'" for x in xs)
w = execute_sql(f"""SELECT CAST(min(created_at) AS varchar) a, CAST(max(created_at) AS varchar) b, count(*) n, count(DISTINCT iap_id) k
  FROM v1090.ods_user_order WHERE partition_date BETWEEN '2026-09-20' AND '2026-10-10' AND pay_status=1 AND actual_charge>0
  AND server_id IN ({q(SRV)}) AND iap_id IN ({q(TB)})""", "TRINO_HF")[0]
sk = execute_sql(f"""SELECT CAST(min(created_at) AS varchar) a, CAST(max(created_at) AS varchar) b, count(DISTINCT user_id) u
  FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-09-20' AND '2026-10-10' AND change_type='1' AND asset_id='Item_81157'""", "TRINO_HF")[0]
print("寻宝订单", w, "| 星辉蛋糕城发放", sk)
L = "2026-09-28 00:00:00"; E = "2026-10-05 08:00:00"      # 先按周年 W4 寻宝 09-28~10-04（README）；下面打印的首末单用来核
RL = "2026-09-27"
rows = execute_sql(f"""
WITH rl AS (SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{RL}' GROUP BY 1),
o AS (SELECT user_id, iap_id, pay_price p FROM v1090.ods_user_order
  WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-06' AND pay_status=1 AND actual_charge>0
    AND created_at >= TIMESTAMP '{L}' AND created_at < TIMESTAMP '{E}' AND server_id IN ({q(SRV)})),
u AS (SELECT user_id, sum(p) rev, sum(CASE WHEN iap_id IN ({q(TB)}) THEN p ELSE 0 END) tb,
        sum(CASE WHEN iap_id IN ({q(TB)}) THEN 1 ELSE 0 END) n_tb FROM o GROUP BY 1),
s AS (SELECT DISTINCT user_id FROM v1090.ods_user_asset WHERE partition_date BETWEEN '2026-09-27' AND '2026-10-10'
        AND change_type='1' AND asset_id='Item_81157')
SELECT u.user_id, COALESCE(rl.rlevel,'none') rlevel, u.rev, u.tb, u.n_tb, CASE WHEN s.user_id IS NOT NULL THEN 1 ELSE 0 END got
FROM u LEFT JOIN rl ON u.user_id=rl.user_id LEFT JOIN s ON u.user_id=s.user_id""", "TRINO_HF")
print("rows", len(rows))
got_all = execute_sql(f"""SELECT COALESCE(rl.rlevel,'none') rlevel, count(DISTINCT a.user_id) u FROM v1090.ods_user_asset a
  LEFT JOIN (SELECT user_id, max(rlevel) rlevel FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090 AND partition_date='{RL}' GROUP BY 1) rl ON a.user_id=rl.user_id
  WHERE a.partition_date BETWEEN '2026-09-27' AND '2026-10-10' AND a.change_type='1' AND a.asset_id='Item_81157' GROUP BY 1""", "TRINO_HF")
RLN = {"chaoR":"超R","daR":"大R","zhongR":"中R","xiaoR":"小R","none":"快照外"}
agg = collections.defaultdict(collections.Counter)
for r in rows:
    if float(r["rev"] or 0) <= 0: continue
    k = RLN.get(r["rlevel"], r["rlevel"]); tb = float(r["tb"] or 0)
    for kk in (k, "合计"):
        a = agg[kk]; a["payers"] += 1
        if tb > 0: a["b"] += 1; a["r"] += tb; a["n"] += int(r["n_tb"]); a["max"] = max(a["max"], tb)
        if int(r["got"]): a["got_payer"] += 1; a["got_tb"] += tb
out = {}
for k in ["超R","大R","中R","小R","快照外","合计"]:
    a = agg[k]; p = a["payers"] or 1
    out[k] = dict(payers=a["payers"], buyers=a["b"], rate=round(a["b"]/p*100,1), rev=round(a["r"],2), arpu=round(a["r"]/p,2),
                  arppu=round(a["r"]/a["b"],2) if a["b"] else 0, orders_per=round(a["n"]/a["b"],2) if a["b"] else 0, max=round(a["max"],2),
                  skin_got_payers=a["got_payer"])
gotR = {RLN.get(r["rlevel"], r["rlevel"]): int(r["u"]) for r in got_all}
gotR["合计"] = sum(gotR.values())
json.dump(dict(window=dict(L=L, E=E, rl=RL, servers=len(SRV)), orders_span=w, skin_span=sk, by_r=out, skin_got_all=gotR),
          open(os.path.join(D, "cmp_treasure.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, v, "| 拿到皮肤(全部)", gotR.get(k, 0))
