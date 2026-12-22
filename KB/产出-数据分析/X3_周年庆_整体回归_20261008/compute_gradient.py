"""节日内玩家付费梯度（每人节日花费分档 × R级）→ gradient.json。
用途：定节日累充「花多少钱至少拿一个限定皮肤」的额度线。口径同 compute.py（96 服 / 170 节日包 / pay_price 剔测试单）。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute_gradient.py <本目录>
"""
import sys, json, os
sys.argv = [sys.argv[0], sys.argv[1]]
OUT = sys.argv[1]
src = open(os.path.join(OUT, "compute.py"), encoding="utf-8").read()
src = src.split("def run(")[0]          # 复用 compute.py 的口径/包清单/base()，不跑它的查询
exec(compile(src, "compute_head", "exec"))
B = "CASE WHEN s<50 THEN '0050' WHEN s<100 THEN '0100' WHEN s<200 THEN '0200' WHEN s<300 THEN '0300' WHEN s<500 THEN '0500' " \
    "WHEN s<800 THEN '0800' WHEN s<1200 THEN '1200' WHEN s<2000 THEN '2000' WHEN s<3000 THEN '3000' WHEN s<5000 THEN '5000' ELSE '9999' END"
res = {}
for key, base_sql, rj_day in (("anniv", AB, "2026-09-03"), ("circus", CB, "2026-07-30")):
    RJ = f"LEFT JOIN {m.rl_join(rj_day)} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join(rj_day)} lt ON o.user_id=lt.user_id"
    bq = base_sql.replace("FROM v1090.ods_user_order o WHERE", f"FROM v1090.ods_user_order o {RJ} WHERE")
    pk = ids if key == "anniv" else c_ids
    per_user = f"SELECT o.user_id uid, max({RC}) rb, sum({REV}) s {bq} AND o.iap_id IN ({inl(pk)}) GROUP BY 1"
    res[key + "_bucket"] = m.query(f"SELECT {B} bk, rb, count(*) n, round(sum(s),0) rev FROM ({per_user}) t GROUP BY 1,2", 2000)
    res[key + "_pct"] = m.query(f"""SELECT count(*) users, round(sum(s),0) rev,
      round(approx_percentile(s,0.5),0) p50, round(approx_percentile(s,0.75),0) p75, round(approx_percentile(s,0.9),0) p90,
      round(approx_percentile(s,0.95),0) p95, round(approx_percentile(s,0.99),0) p99 FROM ({per_user}) t""", 10)
    res[key + "_pct_by_r"] = m.query(f"""SELECT rb, count(*) users, round(approx_percentile(s,0.25),0) p25, round(approx_percentile(s,0.5),0) p50,
      round(approx_percentile(s,0.75),0) p75, round(approx_percentile(s,0.9),0) p90 FROM ({per_user}) t GROUP BY rb""", 50)
json.dump(res, open(os.path.join(OUT, "gradient.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", {k: len(v) for k, v in res.items()})
