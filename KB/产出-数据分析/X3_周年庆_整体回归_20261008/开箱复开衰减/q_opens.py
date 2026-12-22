r"""开箱复开衰减 · 两池开箱次数分布 + 大奖拿到人数（只读）。开箱次数 = Item_1226 钥匙 change_type='2' 消耗量（两池共用钥匙，按窗口切）。
运行：cd C:\ADHD_agent\skills\x3-festival-monitor && python <本文件> → 同目录 opens.json"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
SF = m.SERVER_FILTER.replace("o.server_id", "server_id")
W = {"池1": ("2026-09-04 08:00:00", "2026-09-14 08:00:00", "2026-09-03", "2026-09-15"),
     "池2": ("2026-09-21 08:00:00", "2026-09-28 08:00:00", "2026-09-20", "2026-09-29")}
out = {}
for k, (a, b, pa, pb) in W.items():
    r = m.query(f"""WITH u AS (SELECT user_id, sum(TRY_CAST(change_count AS bigint)) n FROM v1090.ods_user_asset
      WHERE asset_id='Item_1226' AND change_type='2' AND partition_date BETWEEN '{pa}' AND '{pb}'
      AND created_at >= TIMESTAMP '{a}' AND created_at < TIMESTAMP '{b}' {SF} GROUP BY 1),
     r AS (SELECT n, row_number() OVER (ORDER BY n DESC) rk FROM u)
    SELECT count(*) openers, sum(n) opens, sum(CASE WHEN n>=2500 THEN 1 ELSE 0 END) ge2500, sum(CASE WHEN n>=5000 THEN 1 ELSE 0 END) ge5000,
      sum(CASE WHEN n>=1000 THEN 1 ELSE 0 END) ge1000, max(CASE WHEN rk=20 THEN n END) top20_line, max(n) top1, round(approx_percentile(n,0.5),0) median FROM r""")[0]
    out[k] = r
# 大奖获得：传说基础皮（5000 抽阶段奖）/ 至尊组件（Top20 榜奖）
out["grand_prize_receivers"] = m.query(f"""SELECT asset_id, reason_id, count(distinct user_id) users, min(created_at) first_at FROM v1090.ods_user_asset
  WHERE change_type='1' AND asset_id IN ('Item_5304302','Item_5304311','Item_53014','Item_5301411') AND partition_date BETWEEN '2026-09-03' AND '2026-10-06' {SF}
  GROUP BY 1,2 ORDER BY 1,2""")
out["note"] = "池1 10 天 / 池2 7 天；RankCfg 2010/2012 门槛见 README；96 服"
json.dump(out, open(os.path.join(HERE, "opens.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
