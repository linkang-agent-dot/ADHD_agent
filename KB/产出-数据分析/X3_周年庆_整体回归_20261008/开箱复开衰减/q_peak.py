"""池1 头部 47 人：7 月常态 vs 08-21~09-03 高点 vs 节后，按 dim_iap.iap_type 拆花费，看高点是什么拉起来的。写 peak.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
pu = json.load(open(os.path.join(OUT, "head_compare.json"), encoding="utf-8"))["per_user"]
ids = ",".join(f"'{x}'" for x in pu)
rows = m.query(f"""SELECT CASE WHEN o.created_at < TIMESTAMP '2026-07-31 08:00:00' THEN 'a.7月 07-03~07-31(28天)'
   WHEN o.created_at >= TIMESTAMP '2026-08-21 08:00:00' AND o.created_at < TIMESTAMP '2026-09-04 08:00:00' THEN 'b.高点 08-21~09-04(14天)'
   WHEN o.created_at >= TIMESTAMP '2026-10-02 08:00:00' THEN 'c.节后 10-02~10-08(6天)' END w,
  COALESCE(d.iap_type,'未知') t, round(sum(o.pay_price),0) rev, count(distinct o.user_id) u
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-07-02' AND '2026-10-08'
  AND o.created_at >= TIMESTAMP '2026-07-03 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' AND o.user_id IN ({ids})
 GROUP BY 1,2""", 500)
rows = [r for r in rows if r["w"]]
days = {"a": 28, "b": 14, "c": 6}
json.dump(rows, open(os.path.join(OUT, "peak.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
tab = {}
for r in rows: tab.setdefault(r["t"], {})[r["w"][0]] = r["rev"] / 47 / days[r["w"][0]]
print("分类 | 7月 每人每天 | 高点 | 节后")
for t, v in sorted(tab.items(), key=lambda kv: -kv[1].get("b", 0)):
    print(f"{t} | ${v.get('a',0):.1f} | ${v.get('b',0):.1f} | ${v.get('c',0):.1f}")
