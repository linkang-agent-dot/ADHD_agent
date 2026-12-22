"""近半年(2026-04-08~10-08) 所有通过礼包(buy_gift)发出主城皮肤道具(Item_81xxx / Skin_81xxx)的 iap，全服。写 skin_packs_6m.json。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
rows = m.query("""SELECT a.reason_sub_id iap, a.asset_id, max(d.iap_id_name) nm, max(d.iap_price) pr, max(d.iap_type) t1,
  count(distinct a.user_id) u, min(a.created_at) f, max(a.created_at) l
 FROM v1090.ods_user_asset a LEFT JOIN v1090.dim_iap d ON a.reason_sub_id=d.iap_id
 WHERE a.change_type='1' AND a.partition_date BETWEEN '2026-04-08' AND '2026-10-08' AND a.reason_id LIKE 'buy_gift%'
  AND (a.asset_id LIKE 'Item_81%' OR a.asset_id LIKE 'Skin_81%') AND length(a.asset_id) BETWEEN 10 AND 11
 GROUP BY 1,2 ORDER BY 6 DESC""", 500)
by = {}
for r in rows: by.setdefault(r["iap"], r)
ids = ",".join(f"'{k}'" for k in by if k)
mon = m.query(f"""SELECT o.iap_id, substr(o.partition_date,1,7) mon, count(distinct o.user_id) u, round(sum(o.pay_price),0) rev FROM v1090.ods_user_order o
 WHERE o.pay_status=1 AND o.actual_charge>0 AND o.partition_date BETWEEN '2026-04-08' AND '2026-10-08' AND o.created_at >= TIMESTAMP '2026-04-08 00:00:00' AND o.iap_id IN ({ids}) GROUP BY 1,2 ORDER BY 1,2""", 500) if ids else []
json.dump({"items": rows, "monthly": mon}, open(os.path.join(OUT, "skin_packs_6m.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r["iap"], r["asset_id"], r["nm"], r["pr"], r["t1"], r["u"], str(r["f"])[:10], str(r["l"])[:10])
print("--")
for r in mon: print(r["iap_id"], r["mon"], r["u"], r["rev"])
