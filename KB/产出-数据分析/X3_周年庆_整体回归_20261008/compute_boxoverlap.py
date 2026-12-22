"""开箱池1 vs 池2 买家重叠：池1(09-04~09-14) / 池2(09-21~09-28) 开箱线(连锁+钥匙锚点+福箱BP)每人花费，按池1花费分档看池2回购。追加 gt.json 的 box_overlap。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
box = [k for k, v in gt["pack_module"].items() if v in ("开箱豪礼连锁", "钥匙锚点", "福箱通行证")]
inl = ",".join(f"'{x}'" for x in box)
rows = m.query(f"""WITH o AS (SELECT o.user_id, CASE WHEN o.created_at < TIMESTAMP '2026-09-14 08:00:00' THEN 1 ELSE 2 END pool, o.pay_price p
  FROM v1090.ods_user_order o WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-09-29'
  AND ((o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-09-14 08:00:00') OR (o.created_at >= TIMESTAMP '2026-09-21 08:00:00' AND o.created_at < TIMESTAMP '2026-09-28 08:00:00'))
  AND o.iap_id IN ({inl}) {m.SERVER_FILTER}),
 u AS (SELECT user_id, sum(CASE WHEN pool=1 THEN p ELSE 0 END) p1, sum(CASE WHEN pool=2 THEN p ELSE 0 END) p2 FROM o GROUP BY 1)
SELECT CASE WHEN p1>=585 THEN 'a.池1≥$585' WHEN p1>=100 THEN 'b.池1 $100-584' WHEN p1>0 THEN 'c.池1 <$100' ELSE 'd.池1没买' END seg,
  count(*) users, sum(CASE WHEN p2>0 THEN 1 ELSE 0 END) back, round(sum(p1),0) p1, round(sum(p2),0) p2,
  sum(CASE WHEN p2>=p1 AND p1>0 THEN 1 ELSE 0 END) p2_ge_p1
 FROM u GROUP BY 1 ORDER BY 1""", 50)
gt["box_overlap"] = rows
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r)
