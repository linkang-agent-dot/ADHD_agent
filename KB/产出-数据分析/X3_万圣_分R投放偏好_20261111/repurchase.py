"""万圣节日内复购结构 → repurchase.json
每个节日买家：节日付费天数（北京 08:00 日切）、买过几段（S1/S2/S3）、买过几条线、节日花费；按 R 汇总。
口径同 ..\\X3_万圣_整体回归_20261109（102 服 / 节日包 / pay_price 剔测试单 / R 级 10-15 快照）。"""
import sys, json, os, io
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_halloween_daily as m
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "..", "X3_万圣_整体回归_20261109", "line_r.json"), encoding="utf-8"))["packs"]
inl = lambda a: ",".join("'%s'" % x for x in a)
LINES = ["福箱线", "弹珠线", "猜酒杯线", "大富翁线", "外显直售", "货架"]
lineflag = " + ".join("max(CASE WHEN o.iap_id IN (%s) THEN 1 ELSE 0 END)" % inl(P[l]) for l in LINES)
per = f"""SELECT o.user_id uid, max({m.RCLASS}) rb, sum(o.pay_price) s, count(*) orders,
  count(distinct date(o.created_at - INTERVAL '8' HOUR)) days,
  max(CASE WHEN o.created_at < TIMESTAMP '2026-10-26 08:00:00' THEN 1 ELSE 0 END) s1,
  max(CASE WHEN o.created_at >= TIMESTAMP '2026-10-26 08:00:00' AND o.created_at < TIMESTAMP '2026-10-31 08:00:00' THEN 1 ELSE 0 END) s2,
  max(CASE WHEN o.created_at >= TIMESTAMP '2026-10-31 08:00:00' THEN 1 ELSE 0 END) s3,
  {lineflag} nl
FROM v1090.ods_user_order o LEFT JOIN {m.rl_join('2026-10-15')} rl ON o.user_id=rl.user_id LEFT JOIN {m.ltv_join('2026-10-15')} lt ON o.user_id=lt.user_id
WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-10-15' AND '2026-11-08'
AND o.created_at >= TIMESTAMP '2026-10-16 08:00:00' AND o.created_at < TIMESTAMP '2026-11-07 08:00:00' {m.SERVER_FILTER}
AND o.iap_id IN ({inl(P['全部节日包'])}) GROUP BY 1"""
out = {}
out["by_r"] = m.query(f"""SELECT rb, count(*) buyers, round(sum(s),0) rev, round(avg(days),1) days_avg, approx_percentile(days,0.5) days_p50, round(avg(orders),1) orders_avg,
  count_if(days=1) d1, count_if(days BETWEEN 2 AND 3) d2_3, count_if(days BETWEEN 4 AND 7) d4_7, count_if(days>=8) d8,
  round(sum(CASE WHEN days=1 THEN s ELSE 0 END),0) rev_d1, round(sum(CASE WHEN days BETWEEN 2 AND 3 THEN s ELSE 0 END),0) rev_d2_3,
  round(sum(CASE WHEN days BETWEEN 4 AND 7 THEN s ELSE 0 END),0) rev_d4_7, round(sum(CASE WHEN days>=8 THEN s ELSE 0 END),0) rev_d8,
  count_if(s1+s2+s3=1) seg1, count_if(s1+s2+s3=2) seg2, count_if(s1+s2+s3=3) seg3,
  count_if(s1=1) in_s1, count_if(s1=1 AND s2=1) s1_s2, count_if(s1=1 AND s3=1) s1_s3, count_if(s2=1) in_s2, count_if(s2=1 AND s3=1) s2_s3, count_if(s3=1) in_s3, count_if(s3=1 AND s1=0 AND s2=0) s3_new,
  round(avg(nl),2) lines_avg, count_if(nl=1) l1, count_if(nl=2) l2, count_if(nl>=3) l3
FROM ({per}) t GROUP BY ROLLUP(rb)""", 50)
out["days_spend"] = m.query(f"""SELECT rb, CASE WHEN days=1 THEN 'a1' WHEN days<=3 THEN 'b2-3' WHEN days<=7 THEN 'c4-7' ELSE 'd8+' END db, count(*) n, round(approx_percentile(s,0.5),0) s50, round(avg(s),0) savg, round(avg(s/days),1) per_day
FROM ({per}) t GROUP BY 1,2""", 100)
json.dump(out, open(os.path.join(HERE, "repurchase.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
for k, v in out.items():
    print(k)
    for r in sorted(v, key=lambda r: (str(r.get("rb")), str(r.get("db")))): print("  ", r)
