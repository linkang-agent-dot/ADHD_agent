"""非节日、非海妖流水按 dim_iap.iap_type / iap_type2 拆：周年前两周(08-21~09-04) vs 周年前两周(09-04~09-18)，看谁在掉。追加 gt.json 的 other_split。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
sql = f"""SELECT COALESCE(d.iap_type,'未知') t1, COALESCE(d.iap_type2,'未知') t2,
 round(sum(CASE WHEN o.created_at < TIMESTAMP '2026-09-04 08:00:00' THEN o.pay_price ELSE 0 END),0) pre,
 round(sum(CASE WHEN o.created_at >= TIMESTAMP '2026-09-04 08:00:00' THEN o.pay_price ELSE 0 END),0) dur,
 count(distinct CASE WHEN o.created_at < TIMESTAMP '2026-09-04 08:00:00' THEN o.user_id END) pre_u,
 count(distinct CASE WHEN o.created_at >= TIMESTAMP '2026-09-04 08:00:00' THEN o.user_id END) dur_u
FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
WHERE o.pay_status=1 AND o.actual_charge > 0 AND o.partition_date BETWEEN '2026-08-20' AND '2026-09-19'
 AND o.created_at >= TIMESTAMP '2026-08-21 08:00:00' AND o.created_at < TIMESTAMP '2026-09-18 08:00:00' {m.SERVER_FILTER}
 AND o.iap_id NOT IN ({inl(ids)}) AND COALESCE(d.iap_type,'') <> '海妖'
GROUP BY 1,2 ORDER BY 3 DESC"""
rows = m.query(sql, 2000); gt["other_split"] = rows
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
rows.sort(key=lambda r: r["dur"] - r["pre"])
for r in rows[:18]: print(r["t1"], r["t2"], r["pre"], r["dur"], r["dur"] - r["pre"], r["pre_u"], r["dur_u"])
print("sum", sum(r["pre"] for r in rows), sum(r["dur"] for r in rows))
