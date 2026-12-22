"""英雄养成道具按 reason_id + reason_sub_id 归到周年模块（周年 31 天，96 服），写 h_gt.json 的 acq_sub。"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]; h = json.load(open(os.path.join(OUT, "h_gt.json"), encoding="utf-8"))
gt = json.load(open(os.path.join(OUT, "..", "gt.json"), encoding="utf-8"))
fest = list(gt["pack_module"].keys()); inl = lambda a: ",".join(f"'{x}'" for x in a)
sfa = m.SERVER_FILTER.replace("o.server_id", "a.server_id")
ITEMS = "a.asset_id IN ('Item_52003','Item_52002','Item_19003','Item_19002','Item_166002','Item_166003','Item_166004','Item_166005','Item_166006')"
h["acq_sub"] = m.query(f"""SELECT a.asset_id item, a.reason_id rid, CASE WHEN a.reason_id='buy_gift' AND a.reason_sub_id NOT IN ({inl(fest)}) THEN '非节日礼包' ELSE a.reason_sub_id END sub,
   count(distinct a.user_id) u, sum(TRY_CAST(a.change_count AS bigint)) q
 FROM v1090.ods_user_asset a WHERE a.change_type='1' AND a.partition_date BETWEEN '2026-09-04' AND '2026-10-05'
  AND a.created_at >= TIMESTAMP '2026-09-04 08:00:00' AND a.created_at < TIMESTAMP '2026-10-05 08:00:00' AND {ITEMS} {sfa}
 GROUP BY 1,2,3 HAVING sum(TRY_CAST(a.change_count AS bigint)) > 200""", 5000)
json.dump(h, open(os.path.join(OUT, "h_gt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
rows = sorted(h["acq_sub"], key=lambda r: -r["q"])
for r in rows[:70]: print(r["item"], r["rid"], r["sub"], r["u"], r["q"])
