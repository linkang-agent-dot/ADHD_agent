"""历届节日主城皮肤(岛屿皮肤永久款) 获得渠道：ods_user_asset 按 皮肤×reason_id×月 聚合（全服）。写 skin_acq.json。
运行：cd C:/ADHD_agent/skills/x3-festival-monitor && python <本目录>/q_skin.py <本目录>"""
import sys, json, os
sys.path.insert(0, r"C:\ADHD_agent\skills\ai-to-sql\scripts"); sys.path.insert(0, r"C:\ADHD_agent\skills\x3-festival-monitor")
import x3_anniversary_daily as m
OUT = sys.argv[1]
SK = ["81001", "81041", "81051", "81081", "81091", "81101", "81111", "81121", "81151", "81152", "81157"]
ids = ",".join(f"'Item_{x}'" for x in SK) + "," + ",".join(f"'Skin_{x}'" for x in SK)
rows = m.query(f"""SELECT a.asset_id, a.reason_id, max(a.reason_sub_id) sub_eg, count(distinct a.reason_sub_id) nsub, substr(a.partition_date,1,7) mon,
  count(distinct a.user_id) u, sum(TRY_CAST(a.change_count AS bigint)) q, min(a.created_at) f, max(a.created_at) l, count(distinct a.server_id) srv
 FROM v1090.ods_user_asset a WHERE a.change_type='1' AND a.partition_date >= '2025-06-01' AND a.asset_id IN ({ids})
 GROUP BY 1,2,5 ORDER BY 1,5""", 5000)
json.dump(rows, open(os.path.join(OUT, "skin_acq.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in rows: print(r["asset_id"], r["reason_id"], r["sub_eg"], r["nsub"], r["mon"], r["u"], r["q"], str(r["f"])[:10], str(r["l"])[:10], r["srv"])
