"""英雄线整体周流水（不挑人，避免回归均值；☠10-08 修正：剔除周年/马戏节日包——节日包里有 $83k 被 dim_iap 归为英雄系/英雄皮肤）：96 服，按 7 天块对齐 09-04 08:00，英雄系 / 英雄皮肤 / 全部；写 h_weekly.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8")); inl = lambda a: ",".join(f"'{x}'" for x in a)
FEST = (f"((o.iap_id IN ({inl(gt['pack_module'])}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR (o.iap_id IN ({inl(gt['circus_pack_module'])}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
rows = m.query(f"""SELECT floor(date_diff('second', TIMESTAMP '2026-09-04 08:00:00', o.created_at)/604800.0) b,
  round(sum(CASE WHEN d.iap_type='英雄系' THEN o.pay_price ELSE 0 END),0) hero, round(sum(CASE WHEN d.iap_type='英雄皮肤' THEN o.pay_price ELSE 0 END),0) skin,
  count(distinct CASE WHEN d.iap_type IN ('英雄系','英雄皮肤') THEN o.user_id END) hu, round(sum(o.pay_price),0) total, count(distinct o.user_id) pu
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-07-02' AND '2026-10-08'
  AND o.created_at >= TIMESTAMP '2026-07-03 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {m.SERVER_FILTER} AND NOT {FEST} GROUP BY 1 ORDER BY 1""", 100)
for r in rows: r["b"] = int(float(r["b"]))
json.dump(rows, open(os.path.join(OUT, "h_weekly.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from datetime import date, timedelta
print("块 | 天 | 英雄系/天 | 英雄皮肤/天 | 英雄线买家 | 英雄线占大盘 | 付费人数")
for r in rows:
    d = 6 if r["b"] == 4 else 7; st = date(2026, 9, 4) + timedelta(days=7 * r["b"])
    print(f"{st.isoformat()[5:]} | {d} | ${r['hero']/d:,.0f} | ${r['skin']/d:,.0f} | {r['hu']} | {(r['hero']+r['skin'])/r['total']:.1%} | {r['pu']}")
