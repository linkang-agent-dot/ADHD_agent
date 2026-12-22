"""开放式全量 iap 扫描：黑五窗口内 93 服售出、不在节日包清单里、且 10-10 后才首次出现的 SKU（找漏圈的节日包）。
另附阳性对照：已知节日包 212140（黑五福箱连锁）必须在全量里出现。写 gt.json 的 open_scan。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_blackfriday_daily as m
OUT = sys.argv[1]; gt = json.load(open(os.path.join(OUT, "gt.json"), encoding="utf-8"))
ids = list(gt["pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
rows = m.query(f"""SELECT o.iap_id, max(d.iap_id_name) nm, max(d.iap_type) t1, max(d.iap_type2) t2, max(d.iap_type3) t3,
  min(o.created_at) f, max(o.created_at) l, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev,
  (SELECT min(o2.created_at) FROM v1090.ods_user_order o2 WHERE o2.iap_id=o.iap_id AND o2.pay_status=1 AND o2.partition_date BETWEEN '2026-05-01' AND '2026-12-08') ever_first
 FROM v1090.ods_user_order o LEFT JOIN v1090.dim_iap d ON o.iap_id=d.iap_id
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-11-12' AND '2026-12-08'
  AND o.created_at >= TIMESTAMP '2026-11-13 08:00:00' AND o.created_at < TIMESTAMP '2026-12-07 08:00:00' {m.SERVER_FILTER}
 GROUP BY o.iap_id""", 5000)
assert len(rows) < 5000
assert any(r["iap_id"] == "212140" for r in rows), "阳性对照 212140 缺失，扫描作废"
new = [r for r in rows if r["iap_id"] not in ids and str(r["ever_first"]) >= "2026-11-06"]
gt["open_scan"] = new; gt["open_scan_total_skus"] = len(rows)
json.dump(gt, open(os.path.join(OUT, "gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("窗口内在售 SKU", len(rows), "非节日清单且 10-10 后首次出现", len(new))
for r in sorted(new, key=lambda r: -r["rev"]): print(r["iap_id"], r["nm"], r["t1"], r["t2"], r["t3"], str(r["f"])[5:16], str(r["l"])[5:16], r["u"], r["rev"])
