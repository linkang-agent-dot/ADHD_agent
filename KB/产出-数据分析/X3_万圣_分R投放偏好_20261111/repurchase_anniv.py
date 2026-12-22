"""周年节日内复购结构（对照 repurchase.py）→ repurchase_anniv.json。周年 96 服 / 09-04 08:00~10-05 08:00（31 天）/ R 级 09-03 快照 / 周年节日包=周年整体回归 gt.json pack_module。"""
import sys, json, os, io
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
HERE = os.path.dirname(os.path.abspath(__file__))
packs = json.load(open(os.path.join(HERE, "..", "X3_周年庆_整体回归_20261008", "gt.json"), encoding="utf-8"))["pack_module"]
inl = ",".join("'%s'" % x for x in packs)
per = f"""SELECT o.user_id uid, max({m.RCLASS}) rb, sum(o.pay_price) s, count(distinct date(o.created_at - INTERVAL '8' HOUR)) days,
  max(CASE WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 1 ELSE 0 END) p1,
  max(CASE WHEN o.created_at >= TIMESTAMP '2026-09-14 08:00:00' AND o.created_at < TIMESTAMP '2026-09-21 08:00:00' THEN 1 ELSE 0 END) p2
FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-09-03')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-09-03')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER_VAL} AND o.iap_id IN ({inl}) GROUP BY 1"""
rows = m.query(f"""SELECT rb, CASE WHEN days=1 THEN 'a1' WHEN days<=3 THEN 'b2-3' WHEN days<=7 THEN 'c4-7' ELSE 'd8+' END db, count(*) n, round(sum(s),0) rev,
  round(avg(s/days),1) per_day, round(avg(days),1) days_avg, count_if(p1=1) in_p1, count_if(p1=1 AND p2=1) p1_p2
FROM ({per}) t GROUP BY 1,2""", 200)
med = m.query(f"SELECT rb, count(*) n, approx_percentile(days,0.5) d50, round(avg(days),1) davg FROM ({per}) t GROUP BY 1", 50)
json.dump({"rows": rows, "median": med}, open(os.path.join(HERE, "repurchase_anniv.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for r in sorted(med, key=lambda r: str(r["rb"])): print(r)
for r in sorted(rows, key=lambda r: (str(r["rb"]), r["db"])): print(r)
