"""96 服逐日大盘（07-01~10-07，北京 08:00 切日=UTC 日）：总流水 / 付费人数 / 节日 / 海妖。追加 gt.json 的 daily。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys()); cids = list(gt["circus_pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
fest = (f"((o.iap_id IN ({inl(ids)}) AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00') OR "
        f"(o.iap_id IN ({inl(cids)}) AND o.created_at >= TIMESTAMP '2026-07-31 08:00:00' AND o.created_at < TIMESTAMP '2026-08-14 08:00:00'))")
d = "date_format(o.created_at - INTERVAL '8' HOUR, '%Y-%m-%d')"
rows = m.query(f"""SELECT {d} d, count(distinct o.user_id) payers, round(sum(o.pay_price),0) rev,
 round(sum(CASE WHEN {fest} THEN o.pay_price ELSE 0 END),0) fest, round(sum(CASE WHEN NOT {fest} AND dd.iap_type='海妖' THEN o.pay_price ELSE 0 END),0) siren
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap dd ON o.iap_id=dd.iap_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-06-30' AND '2026-10-08'
  AND o.created_at >= TIMESTAMP '2026-07-01 08:00:00' AND o.created_at < TIMESTAMP '2026-10-08 08:00:00' {m.SERVER_FILTER}
 GROUP BY 1 ORDER BY 1""", 500)
for r in rows: r["other"] = r["rev"] - r["fest"] - r["siren"]
gt["daily"] = rows
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(len(rows))
for r in rows: print(r["d"], r["payers"], r["rev"], r["fest"], r["siren"], r["other"])
