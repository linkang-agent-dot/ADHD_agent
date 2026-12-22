"""英雄线挪账重算：按 7 月(07-03~07-31) 全游戏花费分组（避开 08-21~09-03 高峰的选择偏差），比 7 月 / 高峰 / 周年 / 节后 的英雄线（英雄系+英雄皮肤）每人每天花费，及周年期节日花费。96 服。写 h_july.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8")); inl = lambda a: ",".join(f"'{x}'" for x in a)
fest = f"(o.iap_id IN ({inl(gt['pack_module'])}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00')"
W = "CASE WHEN o.created_at < TIMESTAMP '2026-07-31 08:00:00' THEN 'jul' WHEN o.created_at >= TIMESTAMP '2026-08-21 08:00:00' AND o.created_at < TIMESTAMP '2026-09-04 08:00:00' THEN 'peak' WHEN o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' THEN 'fest' WHEN o.created_at >= TIMESTAMP '2026-10-05 08:00:00' THEN 'post' END"
rows = m.query(f"""WITH o2 AS (SELECT o.user_id, {W} w, o.pay_price p, CASE WHEN d.iap_type IN ('英雄系','英雄皮肤') THEN 1 ELSE 0 END hero, CASE WHEN {fest} THEN 1 ELSE 0 END f
  FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-07-02' AND '2026-10-08'
  AND o.created_at >= TIMESTAMP '2026-07-03 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {m.SERVER_FILTER}),
 u AS (SELECT user_id, sum(CASE WHEN w='jul' THEN p ELSE 0 END) jul FROM o2 GROUP BY 1)
SELECT CASE WHEN u.jul>=1000 THEN 'a.7月≥$1000' WHEN u.jul>=300 THEN 'b.7月$300-999' WHEN u.jul>=50 THEN 'c.7月$50-299' WHEN u.jul>0 THEN 'd.7月<$50' ELSE 'e.7月没付费' END seg,
  count(distinct o2.user_id) users, o2.w, round(sum(o2.p),0) total, round(sum(o2.p*o2.hero),0) hero, round(sum(o2.p*o2.f),0) fest
FROM o2 JOIN u ON o2.user_id=u.user_id WHERE o2.w IS NOT NULL GROUP BY 1,3 ORDER BY 1,3""", 200)
json.dump(rows, open(os.path.join(OUT, "h_july.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
days = {"jul": 28, "peak": 14, "fest": 31, "post": 3}
segn = {}
for r in rows: segn.setdefault(r["seg"], {})[r["w"]] = r
print("分组 | 英雄线每人每天：7月 / 高峰 / 周年 / 节后 | 周年节日每人每天 | 总花费：7月 / 周年 / 节后")
for sgn, v in sorted(segn.items()):
    n = v.get("jul", {}).get("users") or max(x["users"] for x in v.values())
    f = lambda w, k: (v.get(w, {}).get(k, 0) or 0) / n / days[w]
    print(f"{sgn}（{n}人）| ${f('jul','hero'):.1f} / ${f('peak','hero'):.1f} / ${f('fest','hero'):.1f} / ${f('post','hero'):.1f} | ${f('fest','fest'):.1f} | ${f('jul','total'):.1f} / ${f('fest','total'):.1f} / ${f('post','total'):.1f}")
