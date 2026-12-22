"""开放式全量 iap 扫描：周年窗口内 96 服售出、但不在节日包清单里的 SKU，按首次成交时间排序，找漏圈的节日包。写 gt.json 的 open_scan。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
rows = m.query(f"""SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_type) t1, max(d.iap_type2) t2, max(d.iap_price) pr,
  min(o.created_at) f, max(o.created_at) l, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev,
  (SELECT min(o2.created_at) FROM v1090.ods_user_order o2 WHERE o2.iap_id=o.iap_id AND o2.pay_status=1 AND o2.partition_date BETWEEN '2026-06-01' AND '2026-10-06') ever_first
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-09-03' AND '2026-10-06'
  AND o.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND o.created_at < TIMESTAMP '2026-10-05 08:00:00' {m.SERVER_FILTER}
  AND o.iap_id NOT IN ({inl(ids)}) GROUP BY o.iap_id""", 5000)
new = [r for r in rows if str(r["ever_first"]) >= "2026-09-03"]
gt["open_scan"] = new
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("全部非白名单在售", len(rows), "其中 09-03 后才首次出现", len(new))
for r in sorted(new, key=lambda r: str(r["f"])): print(r["iap_id"], r["nm"], r["t1"], r["t2"], r["pr"], str(r["f"])[5:16], str(r["l"])[5:16], r["u"], r["rev"])
