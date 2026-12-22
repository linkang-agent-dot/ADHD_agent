"""万圣：各 R 每个「节日付费日」当天节日花费的分布（定每日累充档位用）→ daily_spend_dist.json。口径同 repurchase.py。"""
import sys, json, os, io
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "X3_万圣_整体回归_20261109", "line_r.json"), encoding="utf-8"))["packs"]["全部节日包"]
inl = ",".join("'%s'" % x for x in P)
ud = f"""SELECT o.user_id uid, date(o.created_at - INTERVAL '8' HOUR) d, max({m.RCLASS}) rb, sum(o.pay_price) s
FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-15' AND '2026-11-08'
AND o.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00' {m.SERVER_FILTER} AND o.iap_id IN ({inl}) GROUP BY 1,2"""
rows = m.query(f"""SELECT rb, count(*) user_days, count(distinct uid) users, round(approx_percentile(s,0.25),1) p25, round(approx_percentile(s,0.5),1) p50, round(approx_percentile(s,0.75),1) p75, round(approx_percentile(s,0.9),1) p90,
  count_if(s>=4.99) ge5, count_if(s>=9.99) ge10, count_if(s>=19.99) ge20, count_if(s>=29.99) ge30, count_if(s>=49.99) ge50, count_if(s>=99.99) ge100, count_if(s>=199.99) ge200
FROM ({ud}) t GROUP BY 1""", 50)
json.dump(rows, open(os.path.join(HERE, "daily_spend_dist.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for r in sorted(rows, key=lambda r: str(r["rb"])):
    n = r["user_days"]; print(r["rb"], "付费日", n, "人", r["users"], "p25/50/75/90", r["p25"], r["p50"], r["p75"], r["p90"], "| 占比 ≥5/10/20/30/50/100/200:", *["%d%%" % round(100 * r[k] / n) for k in ("ge5", "ge10", "ge20", "ge30", "ge50", "ge100", "ge200")])
