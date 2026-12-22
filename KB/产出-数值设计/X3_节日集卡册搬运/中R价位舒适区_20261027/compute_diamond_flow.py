r"""X3 各 R 级「每日钻石收入/消耗」：近 14 天（2026-10-13~10-26，UTC 日），只取这 14 天里有钻石流水 ≥10 天的人（≈天天上线）。
用途：节日集卡册「免费玩家得天天花钻石买卡包」定钻石价位（用户 10-27）。
口径：ods_user_asset asset_id='Item_1002'，change_type 1=获得 2=消耗；R级=10-12 快照+累充兜底；非R=快照/累充都没有的。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/compute_diamond_flow.py <本目录>"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
D0, D1, ASOF = "2026-10-13", "2026-10-26", "2026-10-12"
sql = f"""
WITH u AS (
  SELECT a.user_id, count(distinct a.partition_date) days,
    sum(CASE WHEN a.change_type='1' THEN TRY_CAST(a.change_count AS DOUBLE) ELSE 0 END) gain,
    sum(CASE WHEN a.change_type='2' THEN abs(TRY_CAST(a.change_count AS DOUBLE)) ELSE 0 END) spend, max_by(TRY_CAST(a.balance AS DOUBLE), a.partition_date) bal
  FROM v1090.ods_user_asset a
  WHERE a.asset_id='Item_1002' AND a.partition_date BETWEEN '{D0}' AND '{D1}'
  GROUP BY a.user_id HAVING count(distinct a.partition_date) >= 10)
SELECT {m.RCLASS.replace('o.','u.')} rb, count(*) n,
  approx_percentile(gain/days,0.25) g25, approx_percentile(gain/days,0.5) g50, approx_percentile(gain/days,0.75) g75,
  approx_percentile(spend/days,0.25) s25, approx_percentile(spend/days,0.5) s50, approx_percentile(spend/days,0.75) s75, approx_percentile(bal,0.5) bal50
FROM u LEFT JOIN {m.rl_join(ASOF)} rl ON u.user_id=rl.user_id LEFT JOIN {m.ltv_join(ASOF)} lt ON u.user_id=lt.user_id
GROUP BY 1"""
rows = m.query(sql)
json.dump({"window": [D0, D1], "asof": ASOF, "rows": rows}, open(os.path.join(OUT, "diamond_flow.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(json.dumps(r, ensure_ascii=False, default=str))
